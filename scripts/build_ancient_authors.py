"""Write data/ancient-authors.tsv from the LSJ dump, the TLG map cache and the Diorisis catalog (run from the repository root)."""

import csv
import json
import re
from pathlib import Path

import defusedxml.ElementTree as ET

from okfbuild.sources.lsj_periods import _LSJXMLParser  # the LSJ dump's own parser: parameter entities allowed, general ones refused

DATA = Path(__file__).resolve().parents[1] / "data"
TLG_MAP = DATA / "lsj-tlg-map-cache.json"
FRONT_MATTER = DATA / "lsj" / "grc.lsj.perseus-eng1.xml"
CATALOG = DATA / "diorisis" / "catalog.tsv"
OUTPUT = DATA / "ancient-authors.tsv"

_BRACKET = re.compile(r"\[([^\[\]]+)\]")
_WORK = re.compile(r"^\s*([A-Z][A-Za-z.]*\.)\s*=\s", re.MULTILINE)
_LEGEND = re.compile(r'<item TEIform="item">\s*([^<=]{1,20}?)\s*=\s*([^<]{1,60}?)\s*</item>')
_DESIGNATION = re.compile(r"(?:[^\W\d_]+(?: [^\W\d_]+){0,2})?")  # "Medicus", "Poeta Ethicus", or none; "(Names of ...)" is no designation
GREEK_FORMS = {"0012": "Ὅμηρος", "1799": "Εὐκλείδης"}  # nominatives from web references: the KB holds no correct nominative
ENGLISH_FORMS = {"1799": ["Euclid"]}  # the English name of Euclides, as the notes and the English Wikipedia give it
NOT_AUTHORS = {"Id."}  # "Id." (idem) names the writer cited just before; the cache lists it under many ids
BARE_WORKS = {"0012"}  # LSJ cites Homer's works without his name (Il. 23.620); another writer's work abbreviations, such as C. and H., are ambiguous
UNDECIDED = {"Pers.", "Heracl."}  # bare Pers. is Persius or Aeschylus' Persae, bare Heracl. Heraclas Medicus or Euripides' Heraclidae: the KB's notes settle neither
_VOWELS = set("aeiouy")


def _is_epigrammatist(designation: str) -> bool:
    words = designation.split()
    return "Epigrammaticus" in words and "et" not in words  # "Historicus et Epigrammaticus" (Agathias) is also a historian


def front_matter_items() -> tuple[list[tuple[str, str, list[str]]], list[tuple[str, str, list[str]]], dict[str, list[str]]]:
    """LSJ's "I. Authors and Works" list: the writers with a designation, the writers without one, and each bracket's full names."""
    entries = []  # (name, designation, bracket, work abbreviations)
    for div in ET.parse(FRONT_MATTER, parser=_LSJXMLParser()).getroot().iter("div1"):
        head = div.find("head")
        if head is None or "".join(head.itertext()).strip() != "I. Authors and Works":
            continue
        for item in div.iter("item"):
            text = "".join(item.itertext())
            bold = item.find(".//hi[@rend='bold']")
            bracket = _BRACKET.search(text)
            if bold is None or bracket is None:
                continue
            raw = "".join(bold.itertext()).strip()
            designation = " ".join(text.split(raw, 1)[1].split("[", 1)[0].split())  # "Epicus" in "Homerus Epicus [Hom.]"
            if not _DESIGNATION.fullmatch(designation):
                continue
            name = " ".join(re.sub(r"\([^)]*\)", "", raw).split())  # "Dioscorides (Dioscurides)" is "Dioscorides"
            entries.append((name, designation, bracket.group(1), _WORK.findall(text)))
    # Epigrammatists: the Anthology names them only in brackets, so LSJ does not cite them by abbreviation.
    entries = [entry for entry in entries if not _is_epigrammatist(entry[1])]
    works = {work for _name, designation, _bracket, item_works in entries if designation for work in item_works}
    entries = [entry for entry in entries if entry[1] or entry[2] not in works]
    designated = {bracket for _name, designation, bracket, _works in entries if designation}
    firsts = {(bracket, _first_word(name)) for name, designation, bracket, _works in entries if designation}
    items: list[tuple[str, str, list[str]]] = []
    bare: list[tuple[str, str, list[str]]] = []
    full_names: dict[str, list[str]] = {}
    for name, designation, abbreviation, item_works in entries:
        # A bare name under a bracket that a named writer has is a text (Vetus Testamentum for LXX), unless its first word matches.
        if not designation and abbreviation in designated and (abbreviation, _first_word(name)) not in firsts:
            continue
        if designation:
            items.append((name, abbreviation, item_works))
        else:
            bare.append((name, abbreviation, item_works))
        names = full_names.setdefault(abbreviation, [])
        full = f"{name} {designation}".strip()
        if full not in names:
            names.append(full)
    return items, bare, full_names


def legend_authors(text: str) -> dict[str, str]:
    """LSJ's legend of abbreviations: the writer each one names, such as `Tim.` for Timotheus Lyricus."""
    legend: dict[str, str] = {}
    for abbreviation, name in _LEGEND.findall(text):
        legend.setdefault(abbreviation.strip(), " ".join(name.split()))
    return legend


def _first_word(name: str) -> str:
    words = re.findall(r"[^\W\d_]+", name)  # letters only: "Heliodorus, Scriptor Eroticus" gives "heliodorus"
    return words[0].casefold() if words else ""


def owners(tlg_map: dict[str, list[str]], named: set[str]) -> dict[str, str]:
    """The TLG id each abbreviation belongs to: a shared abbreviation goes to a named id, else to the lower id."""
    owner: dict[str, str] = {}
    for tlg in sorted(tlg_map):
        for abbreviation in tlg_map[tlg]:
            if abbreviation in NOT_AUTHORS:
                continue
            current = owner.get(abbreviation)
            if current is None or (tlg in named and current not in named):
                owner[abbreviation] = tlg
    return owner


def _skeleton(word: str) -> str:
    """The letters of a name without vowels, so that spellings of one name match: `Aristoteles` and `Aristotle`."""
    return "".join(ch for ch in word.casefold() if ch.isalpha() and ch not in _VOWELS)


def _same_start(first: str, second: str) -> bool:
    if first == second:  # "Isaeus" leaves two letters: the same letters are the same name
        return bool(first)
    size = min(len(first), len(second), 4)
    return size >= 3 and first[:size] == second[:size]  # three letters at least: "the" must not match "Theognis"


def _same_writer(item_name: str, catalog_name: str) -> bool:
    """Whether an LSJ entry and a Diorisis name share a name word, up to spelling: `Aristoteles` and `Aristotle`, `Ptolemaeus` and `Ptolemy`."""
    words = [_skeleton(word) for word in catalog_name.split()]
    return any(_same_start(_skeleton(item), word) for item in item_name.split() for word in words)


def unsupported_brackets(owner: dict[str, str], items: list[tuple[str, str, list[str]]], catalog: dict[str, str]) -> set[str]:
    """Brackets a TLG row cannot take: its id has no Diorisis name, or no LSJ entry for the bracket names that writer."""
    names: dict[str, list[str]] = {}
    for name, bracket, _works in items:
        names.setdefault(bracket, []).append(name)
    unsupported = set()
    for bracket, tlg in owner.items():
        if tlg not in catalog:
            unsupported.add(bracket)
        elif bracket in names and not any(_same_writer(name, catalog[tlg]) for name in names[bracket]):
            unsupported.add(bracket)
    return unsupported


def ambiguous_brackets(items: list[tuple[str, str, list[str]]], legend: dict[str, str]) -> set[str]:
    """Brackets that LSJ gives to writers with different first names, where the legend does not say which one."""
    names: dict[str, set[str]] = {}
    for name, bracket, _works in items:
        names.setdefault(bracket, set()).add(name)
    return {
        bracket
        for bracket, found in names.items()
        if bracket not in legend and len({_first_word(name) for name in found}) > 1
    }


def front_matter_by_tlg(
    items: list[tuple[str, str, list[str]]], owner: dict[str, str], legend: dict[str, str], catalog: dict[str, str]
) -> tuple[dict[str, list[str]], dict[str, list[str]]]:
    """The names and work abbreviations of each TLG id; an entry the legend or the Diorisis name contradicts is skipped."""
    names: dict[str, list[str]] = {}
    works: dict[str, list[str]] = {}
    for name, bracket, item_works in items:
        tlg = owner.get(bracket)
        if tlg is None or (bracket in legend and _first_word(legend[bracket]) != _first_word(name)):
            continue
        if tlg in catalog and not _same_writer(name, catalog[tlg]):
            continue
        names.setdefault(tlg, []).append(name)
        works.setdefault(tlg, []).extend(item_works)
    return names, works


def _forms(tlg: str, catalog: dict[str, str], front_names: dict[str, list[str]]) -> list[str]:
    """A writer's name forms: the Diorisis name, then LSJ's names, then the Greek nominative, then the English one."""
    own = [catalog[tlg]] if tlg in catalog else []
    greek = [GREEK_FORMS[tlg]] if tlg in GREEK_FORMS else []
    english = ENGLISH_FORMS.get(tlg, [])
    return list(dict.fromkeys(own + front_names.get(tlg, []) + greek + english))


def _group_name(names: list[str]) -> str:
    """One name for the writers of one bracket: `Heraclitus (Paradoxographus/Philosophus)`, or the name itself for one writer."""
    if len(names) == 1:
        return names[0]
    designations = [designation for designation in dict.fromkeys(" ".join(name.split()[1:]) for name in names) if designation]
    head = names[0].split()[0]
    return f"{head} ({'/'.join(designations)})" if designations else head


def lsj_rows(
    full_names: dict[str, list[str]], legend: dict[str, str], held: set[str], undecided: set[str]
) -> list[tuple[str, str, list[str], list[str]]]:
    """A bracket no TLG row holds gets one row named as LSJ names its writer, or one row per writer when first names differ."""
    rows = []
    for bracket in sorted(full_names):
        if bracket in held:
            continue
        names = full_names[bracket]
        if bracket in legend:
            names = [name for name in names if name == legend[bracket]] or [name for name in names if _first_word(name) == _first_word(legend[bracket])] or names
        if bracket in undecided or len({_first_word(name) for name in names}) > 1:
            rows.extend(("LSJ", name, [], []) for name in names)
        else:
            rows.append(("LSJ", _group_name(names), [], [bracket]))
    return rows


def main() -> None:
    tlg_map = json.loads(TLG_MAP.read_text(encoding="utf-8"))["map"]
    catalog: dict[str, str] = {}
    with CATALOG.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            catalog.setdefault(row["tlgAuthor"].strip().zfill(4), row["author"].strip())
    items, bare, full_names = front_matter_items()
    legend = legend_authors(FRONT_MATTER.read_text(encoding="utf-8"))

    undecided = ambiguous_brackets(items + bare, legend) | UNDECIDED
    owner = {bracket: tlg for bracket, tlg in owners(tlg_map, set(catalog) | set(GREEK_FORMS)).items() if bracket not in undecided}
    dropped = unsupported_brackets(owner, items, catalog)
    owner = {bracket: tlg for bracket, tlg in owner.items() if bracket not in dropped}
    front_names, front_works = front_matter_by_tlg(items + bare, owner, legend, catalog)

    rows = []
    for tlg in sorted(tlg_map):
        works = {work for work in front_works.get(tlg, []) if owner.get(work, tlg) == tlg} if tlg in BARE_WORKS else set()
        abbreviations = sorted({bracket for bracket, owned_by in owner.items() if owned_by == tlg} | works)
        if tlg in catalog and abbreviations:
            forms = _forms(tlg, catalog, front_names)
            rows.append((tlg, forms[0], forms[1:], abbreviations))
    rows += lsj_rows(full_names, legend, set(owner), undecided)

    with OUTPUT.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write("tlg\tname\taliases\tabbreviations\n")
        for tlg, name, aliases, abbreviations in rows:
            handle.write(f"{tlg}\t{name}\t{'; '.join(aliases)}\t{'; '.join(abbreviations)}\n")
    print(f"{len(rows)} rows written to {OUTPUT}; {len(undecided)} shared brackets unowned; {len(dropped)} TLG brackets dropped")


if __name__ == "__main__":
    main()
