"""Ancient writers as LSJ cites them, from data/ancient-authors.tsv (built by scripts/build_ancient_authors.py)."""

import functools
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

TABLE = Path(__file__).resolve().parent.parent / "data" / "ancient-authors.tsv"

# An LSJ citation: an abbreviation, an optional work abbreviation (`Hom. Il. 2`, `Arist. de An. 412a1`), then a passage number.
_CITATION = re.compile(r"(?<![\w.])(?P<abbr>[A-Z][A-Za-z]*(?:\.[A-Za-z]+)*\.)(?:\s+(?:de\s+)?(?P<work>[A-Z][A-Za-z]*(?:\.[A-Za-z]+)*\.?))?\s+\d")
_DATE_ERAS = {("A", "D"), ("B", "C")}  # "iii A. D. 12" is a date, not a citation
_FOOTNOTE_DEFINITION = re.compile(r"^\[\^[^\]]+\]:.*$", re.MULTILINE)
_CAPS_BEFORE = re.compile(r"\b[A-Z]{2,}\s$")  # `LXX Is. 5`: the Septuagint's Isaiah, not Isaeus
# The Septuagint is cited by book and chapter, with no period after LXX: `LXX Ge. 49.19`, `LXX 1 Ki. 10.21`.
_SEPTUAGINT = re.compile(r"(?<![\w.])LXX\s+(?:\d\s+)?(?:[A-Z][A-Za-z]*(?:\.[A-Za-z]+)*\.?\s+)?\d[\d.()]*")
# A commentary names the work it comments on, which its writer does not: `Herm. in Phdr. p.146A.` is Hermias, not Phaedrus.
_COMMENTARY = re.compile(r"(?<![\w.])(?P<abbr>[A-Z][A-Za-z]*(?:\.[A-Za-z]+)*\.) in [A-Z][A-Za-z]*(?:\.[A-Za-z]+)*\.\s*(?:p\.\s*)?\d+[A-Za-z]?")
# An abbreviation with no final period, a space, a hyphen or a non-ASCII letter: `_CITATION` cannot match it.
_PLAIN_FORM = re.compile(r"[A-Z][A-Za-z]*(?:\.[A-Za-z]+)*\.")
# Bare title abbreviations LSJ cites after another writer's citation, with the writers that have each title.
_TITLES = {
    "Th.": {"Ar.", "Hes."},  # Thesmophoriazusae, Theogony
    "Lys.": {"Ar."},  # Lysistrata
    "Pl.": {"Ar."},  # Plutus
    "Men.": {"Pl."},  # Meno
    "Alc.": {"E.", "Pl."},  # Alcestis, Alcibiades
    "Epin.": {"Pl."},  # Epinomis
    "Luc.": {"Plu."},  # Plutarch's Lives: Lucullus, Pompeius, Cicero, Phocion
    "Pomp.": {"Plu."},
    "Cic.": {"Plu."},
    "Phoc.": {"Plu."},
}
_BOOK_CITED = {"Ph."}  # Philo is cited by volume and page (`Ph. 1.270`): a bare `Ph. 205` is Philoctetes, Phoenissae or Physica


@dataclass(frozen=True)
class Writer:
    name: str
    aliases: tuple[str, ...]
    abbreviations: tuple[str, ...]
    tlg: str = ""


@functools.cache
def writers() -> tuple[Writer, ...]:
    """The table's rows in file order, which is TLG id order."""
    lines = TABLE.read_text(encoding="utf-8").splitlines()[1:]
    return tuple(_writer(line) for line in lines if line.strip())


def _writer(line: str) -> Writer:
    tlg, name, aliases, abbreviations = line.split("\t")
    return Writer(name, _split(aliases), _split(abbreviations), tlg)


def _split(field: str) -> tuple[str, ...]:
    return tuple(part.strip() for part in field.split(";") if part.strip())


@functools.cache
def _owners() -> dict[str, Writer]:
    owners: dict[str, Writer] = {}
    for writer in writers():
        for abbreviation in writer.abbreviations:
            owners.setdefault(abbreviation, writer)  # a shared abbreviation goes to the first row
    return owners


def owner_of(abbreviation: str) -> Writer | None:
    """The writer an LSJ abbreviation such as `Il.` or `Euc.` stands for, or None."""
    return _owners().get(abbreviation)


@functools.cache
def _irregular_citation() -> re.Pattern[str] | None:
    """A passage citation of each owned abbreviation that `_CITATION` cannot match, such as `Antipho 2.1.5`."""
    forms = sorted((form for form in _owners() if form != "LXX" and not _PLAIN_FORM.fullmatch(form)), key=len, reverse=True)
    if not forms:
        return None
    alternatives = "|".join(re.escape(form) for form in forms)
    return re.compile(rf"(?<![\w.])(?:{alternatives})(?=(?P<passage>\s+(?:[A-Z][A-Za-z]*(?:\.[A-Za-z]+)*\.?\s+)?\d))")


def _body_text(body: str) -> str:
    return _FOOTNOTE_DEFINITION.sub("", body)


def _blank(match: re.Match[str]) -> str:
    return " " * len(match[0])  # the same length, so every offset in the text stays valid


@functools.cache
def cited_passages(body: str) -> frozenset[tuple[str, int, int]]:
    """The (writer name, start, end) spans of the citations the body makes: offsets into `_body_text(body)`, such as the span of `Euc. 1`."""
    spans: set[tuple[str, int, int]] = set()
    text = _body_text(body)
    septuagint = owner_of("LXX")
    if septuagint is not None:
        spans.update((septuagint.name, match.start(), match.end()) for match in _SEPTUAGINT.finditer(text))
    text = _SEPTUAGINT.sub(_blank, text)  # the book in `LXX Ge. 49.19` is not a writer
    for match in _COMMENTARY.finditer(text):  # the commentator is cited; the work it comments on is not
        commentator = owner_of(match["abbr"])
        if commentator is not None:
            spans.add((commentator.name, match.start(), match.end()))
    text = _COMMENTARY.sub(_blank, text)  # unowned commentators too: the work is still not cited
    irregular = _irregular_citation()
    if irregular is not None:
        for match in irregular.finditer(text):
            writer = owner_of(match[0])
            if writer is not None:
                spans.add((writer.name, match.start(), match.end("passage")))  # the span reaches the passage's first digit, as `_CITATION`'s does
        text = irregular.sub(_blank, text)
    current = None  # the abbreviation of the last writer the note cites
    for match in _CITATION.finditer(text):
        abbr = match["abbr"]
        if (abbr.rstrip("."), (match["work"] or "").rstrip(".")) in _DATE_ERAS:
            continue
        if _CAPS_BEFORE.search(text, max(0, match.start() - 8), match.start()):
            continue
        writer = owner_of(abbr)
        if writer is None:
            continue  # an unowned abbreviation keeps the current writer
        bare = not match["work"] and not re.match(r"\d+\.(?!\d+[a-e])", text[match.end() - 1:])  # `1.118b` is a Stephanus page, not a book
        if bare and (current in _TITLES.get(abbr, ()) or abbr in _BOOK_CITED):
            continue  # a bare title: `Ar. Nu. 551, Lys. 20` is Lysistrata, not Lysias; `Ph. 205` is Philoctetes
        spans.add((writer.name, match.start(), match.end()))
        current = abbr
    return frozenset(spans)


def cited_writers(body: str) -> frozenset[str]:
    """The names of the writers the note body cites by passage, such as `Euc. 1.5` or `Hom. Il. 2`."""
    return frozenset(name for name, _start, _end in cited_passages(body))


def credited_for(body: str, reference: str) -> frozenset[str]:
    """The writers the body credits with the whole, numbered passage `reference`, where a citation span of theirs contains it."""
    if not re.search(r"\d", reference):
        return frozenset()
    words = r"\s+".join(re.escape(word) for word in reference.split())
    starts = [match.start() for match in re.finditer(rf"(?<![\w.]){words}(?!\w|\.\d)", _body_text(body))]
    return frozenset(name for name, start, end in cited_passages(body) if any(start <= at < end for at in starts))


def fold(text: str) -> str:
    """Lowercase and without accents, final sigma as sigma: "Homér" and "homer" compare equal."""
    decomposed = unicodedata.normalize("NFD", text)
    unaccented = "".join(char for char in decomposed if not unicodedata.combining(char))
    return unaccented.casefold()


@functools.cache
def name_forms() -> dict[str, frozenset[str]]:
    """Every name form of every writer in the table, folded, mapped to the table names it belongs to: `apollodorus` -> both Apollodorus rows."""
    forms: dict[str, set[str]] = {}
    for writer in writers():
        for form in (writer.name, *writer.aliases):
            forms.setdefault(fold(form), set()).add(writer.name)
    return {form: frozenset(names) for form, names in forms.items()}


def canonical_name(name: str) -> str:
    """The table name a name stands for (`homerus` -> `Homer`); a name that two writers share stays as it is."""
    names = name_forms().get(fold(name), frozenset())
    return next(iter(names)) if len(names) == 1 else name


@functools.cache
def _by_name() -> dict[str, Writer]:
    return {writer.name: writer for writer in writers()}


def row(name: str) -> dict | None:
    """The table row a name stands for, as a note's metadata: name, aliases, abbreviations, and the TLG id (None where LSJ gives none)."""
    writer = _by_name().get(canonical_name(name))
    if writer is None:
        return None
    return {
        "name": writer.name,
        "aliases": list(writer.aliases),
        "abbreviations": list(writer.abbreviations),
        "tlg": writer.tlg if writer.tlg.isdigit() else None,
    }
