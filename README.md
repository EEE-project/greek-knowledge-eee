# greek-knowledge-eee

A Greek language & culture knowledge base in Google's Open Knowledge
Format (OKF v0.2), built on the Ελληνικά Εκπαιδευτικά Εργαλεία (EEE) —
Greek Language Educational Tools — morphology engine. A standalone
personal/research project. Built
by a batch pipeline that reads EEE course lesson materials (starting
with the Odyssey and Kavafis Ithaki courses) and queries the EEE
morphology engine plus several external linguistic sources, producing
plain, checked-in markdown files with YAML-frontmatter
provenance/citation metadata that a person or an AI agent can read
directly.

🔓 Open source: https://codeberg.org/EEE-project/greek-knowledge-eee

💬 Community: https://telegram.me/eee_greek


## Installation

This repo is not a library other packages import — it's cloned and run
directly to (re)generate the knowledge base content:

```bash
git clone https://codeberg.org/EEE-project/greek-knowledge-eee.git
cd greek-knowledge-eee
uv sync --dev
```


## Usage

This repo's code is primarily a Python API, not a CLI -- but a small
`greek-knowledge` CLI (installed via `uv sync --dev`, see
`[project.scripts]`) and a matching `examples/` directory cover the
common cases without wiring anything by hand: read-only exploration of
what this KB's sources know about one word or of what its own files hold,
the one action that regenerates this repo's own tracked words/ content,
validation of any committed concept file, and a record that a rule was
checked against sources:
```bash
uv run greek-knowledge lookup ὕδωρ            # every lemma-keyed source's raw hit
uv run greek-knowledge lookup ὕδωρ --lsj-dump  # a word the LSJ cache lacks: read it from the local dump (slow; saved in data/lsj-cache/)
uv run greek-knowledge build ὕδωρ             # a full Lexical Entry body, unwritten
uv run greek-knowledge query --type grammar --level beginner --dialect attic
uv run greek-knowledge query --type texts --print   # every original text and translation, text only
uv run greek-knowledge query --type grammar,culture --level A2,B1 --period homeric..attic   # several values, a period range
uv run greek-knowledge query --type grammar --period modern --verified   # only rules checked against sources
uv run greek-knowledge query --type grammar --output title,status   # the title and the status of each rule, instead of its description
uv run greek-knowledge regenerate --write     # the ONLY command that regenerates words/
uv run greek-knowledge check                  # validate words/grammar/culture/texts (--fix to auto-repair)
uv run greek-knowledge check culture/cavafy.md  # or scope it to one file/directory
uv run greek-knowledge verify grammar/x.md --by NAME --against WHAT   # record that a rule was checked (see "Verified rules")
uv run greek-knowledge cllg tlg0012.tlg002 10.510   # opt-in: one line of the TLG Odyssey, from the local CLLG corpus (data/cllg/README.md)
uv run greek-knowledge cllg tlg0012.tlg002 --find "ρηγμινα βαθειαν"   # every place of a phrase; case, accents and breathings ignored
uv run python examples/lookup_word.py ὕδωρ    # same as `lookup` (no `--lsj-dump`), as a script
uv run python examples/build_one_concept.py ὕδωρ
uv run python examples/query_knowledge.py --type texts --author Homer
uv run python examples/wire_sources.py        # wire the real sources and say how many lemmas two of them hold
```
`--level` on `query` matches whatever free-text value a concept file's
`level` frontmatter happens to contain -- it is not a validated or fixed
vocabulary. Today's corpus mixes `beginner`, `advanced`, `B1`, and
mostly-empty values; CEFR labels like `A2` used elsewhere in this
project's docs are illustrative, not guaranteed to match anything.
Pass `list` instead of a value to any of `query`'s eight filters
(`--type`, `--level`, `--period`, `--dialect`, `--author`, `--source`, `--work`,
`--language`) to print the values actually in use, with counts, instead
of running a query --
e.g. `uv run greek-knowledge query --level list`. Any other filter given
alongside scopes the tally (`--type grammar --dialect list` shows only
the dialects used on Grammatical Rule entries).

**Several values.** Every `query` filter takes more than one value: repeat the flag
(`--language ru --language en`) or separate the values with a comma (`--language ru,en`, no space after
it). A concept matching *any* of a filter's values is kept, and different filters still combine with
AND -- `--type grammar --level A2,B1 --dialect attic` is the grammar rules that are (A2 or B1) and attic.
A comma followed by a space stays part of the value, because real values contain one
(`--work "Kavafis, Ithaka"`, `--source "Sophocles (1887), curated"` -- exactly as `--source list` prints them).
`--period` also takes a range of the ordered periods `homeric < attic < koine < byzantine < modern`,
ends included: `--period attic..modern` means `attic,koine,byzantine,modern`. A range read backwards
(`attic..homeric`) or with an unknown end matches nothing, and `--level` has no range -- its values are
free text with no order.

**What a match prints.** Each match prints its path and its description. A word note's description is its English LSJ gloss, when LSJ has one. A row of `data/lsj-gloss-overrides.tsv` (columns `lemma`, `gloss`, `source`) replaces that gloss; a blank `gloss` keeps the placeholder. `--output` prints other fields of each note instead: any field of its frontmatter, such as `title`, `level` or `status`. Give several fields with a comma (`--output title,status`) or repeat the flag. A list or a mapping prints as JSON. A field that no matched note has is a usage error. `--print` prints the text of each match: the body of the note, without its metadata, under a header with its path (`--full` is the same flag). `--print` and `--output` cannot be used together. `examples/query_knowledge.py` takes the same flags.

**Writer and source.** `--author` matches the writer of the work a note is about, from the note's `author:` field (`Homer` for the Odyssey texts, `Aristophanes` for the Frogs note). It also matches an ancient writer that a note cites by passage, such as `Il. 23.620` or `Euc. 10.17`. The names and abbreviations come from `data/ancient-authors.tsv`, which `scripts/build_ancient_authors.py` builds from the LSJ dump. To find one passage, write the writer, a comma, a space and the passage as the note writes it (`Il. 23.620`, not `Iliad 23.620`): `--author 'Homer, Il. 23.620'` or `--author 'Euclid, Euc. 10.17'`. The passage must be whole: `--author 'Homer, Il. 23'` does not find `Il. 23.620`. A passage needs its number: `--author 'Homer, Il.'` finds nothing. `--source` matches the author of a cited source: an editor, a producer or a website (`Murray`, `Perseus Digital Library`, `brekekeks.ru`). A note can list one writer under two names, such as `Constantine P. Cavafy (Kavafis, Καβάφης)`, and either name finds it. Latin and English names of an ancient writer work too (`Homerus`, `Euclides`, `Euclid`); Homer and Euclides also match by their Greek names (`Ὅμηρος`, `Εὐκλείδης`). Case and accents are ignored. A writer's exact name finds that writer only (`aristophanes` does not find Aristophanes of Byzantium); a word of a name finds each writer with that word (`apollonius` finds Apollonius Rhodius). A term of three letters or more also finds each name that has a word starting with those letters (`ari` finds Aristophanes), but not the middle of a word; a term of two letters matches only an exact name or a whole word. A name from `--author list` works whole, comma included (`'Stobaeus, Joannes'`). When LSJ gives one abbreviation to two writers with different first names, and the legend does not say which one it means, a citation with that abbreviation is credited to neither (for example `Alex.`, `Ascl.`). Writers who share a first name share one row, such as `Heraclitus (Paradoxographus/Philosophus)`. Septuagint citations such as `LXX Ge. 49.19` are credited to the Septuagint. Abbreviations with no final period (`Antipho 2.1.5`) or with a space (`Crates Com. 2`) are matched too. A commentary credits its commentator: `Herm. in Phdr. p.146A.` is Hermias, not Phaedrus. A bare title after another writer's citation belongs to that writer: `Ar. Nu. 551, Lys. 20` cites Lysistrata, not Lysias. `Pers.` and `Heracl.` are credited to neither, because a bare citation may be Aeschylus' Persae or Euripides' Heraclidae.

**Generated data.** `check --fix` sets some frontmatter fields from the tables under `data/`, as `data/okf-scheme.yaml` says. Today two mappings do this. A culture note whose `author:` names an ancient writer gets an `author_data:` block with the writer's name, other name forms, abbreviations and TLG id. A culture note whose `work:` names a work in `data/works.tsv` gets a `work_data:` block with the title, the TLG id (only for a work by an ancient writer), the Greek title, the date of the work, the source, and the date the source was retrieved; a list in `work:` gives one block per work. `check --mappings auto` (the default) applies every mapping, `check --mappings off` applies none and leaves the blocks as the file has them, and `check --mappings author_data` applies only that mapping. To add a concept type or a column, edit the scheme. A new metadata table needs a lookup function and one entry in `_SOURCES` in `okfbuild/okf.py`.

**Verified rules.** Every concept file carries a `verified:` list, empty until someone checks the file
against sources. `uv run greek-knowledge verify grammar/x.md --by NAME --against WHAT [--against WHAT ...]`
pins a record to the file's current text: who checked it (`by` -- a person, or an AI reviewer named as
such; an AI review is not a human sign-off), the date, what it was checked against (`against`, in words),
and `body_sha256`, a fingerprint of the text (footnotes included). `query --verified` -- a switch, not a
value filter; it also scopes a `list` tally -- returns only concepts whose *current* text has such a record,
so `query --type grammar --period modern --verified` is the modern-grammar selection that has been checked,
while without `--verified` the query also returns drafts nobody has checked (every file starts
`status: draft`, `verified: []`). `check` fails on a record that is malformed or stale: edit a verified rule
and it stops counting until it has been checked again and `verify` re-run. A directory argument verifies
every concept file under it, and nothing is written unless every one passes `check`'s structural checks.

**Reading a text and its translations.** `texts/` holds each work's original (`text.md`) and its
`translations_<lang>.md` files. `query --type texts` selects among them; `--work` (a case-insensitive
substring of the work's title) and `--language` (an exact code: `el`, `en`, `ru`, `grc`) narrow the
selection, and `--print` prints the bodies (the frontmatter is left out; the `<!-- ... -->` provenance
and echo comments are kept):
```bash
uv run greek-knowledge query --type texts --work list                           # which works there are
uv run greek-knowledge query --type texts --work ithaka --language ru --print    # Ithaka, every Russian version
uv run greek-knowledge query --type texts --work ithaka --language ru,en --print # Russian and English together
uv run greek-knowledge query --type texts --work odyssey --language grc --print  # the Odyssey's Greek original
```
For one translator's section, or just a text's verse lines, use the shell, from the repo root:
```bash
awk '/^## Жуковский/{f=1;next} /^## /{f=0} f' texts/odyssey/translations_ru.md   # one translator's section
sed '1,/^---$/d' texts/kavafis_ithaki/text.md | grep -v -E '^(#|<!--|$)'          # just the verse lines
```

`lookup`/`build`/the examples call `okfbuild.wiring.default_source_bundle()`,
a simpler and less cache-optimized wiring than `tests/conftest.py`'s
`real_source_bundle` fixture uses (see that function's own docstring for
the difference). `regenerate` calls `full_source_bundle()` instead --
same wiring, plus a real `LSJPeriodMap` so citations keep their
period/dialect tags (see okfbuild/cli.py's `_cmd_regenerate` docstring
for why `--write` is mandatory, never a default).

For anything beyond lookup/build/regenerate -- LLM gap-filling, or any
wiring these commands don't cover -- wire a `SourceBundle` by hand
instead. Run this with
`uv run python` (a script, or a REPL) from inside this directory — not a
bare `python` or any other environment, even another EEE repo's venv.
This repo has one dependency (`llm-backend-eee`) not on PyPI at all,
pinned via a Codeberg git tag; only `uv`'s own project-managed `.venv/`
here has it installed. Two entry points cover most needs, both taking a
`SourceBundle` -- wire one first (this is the same wiring
`okfbuild.wiring.default_source_bundle()` and `tests/conftest.py`'s
`real_source_bundle` fixture use):
```python
from pathlib import Path
from okfbuild.sources import SourceBundle, eee_engine, wikipedia_client
from okfbuild.sources.morpheus_client import MorpheusClient
from okfbuild.sources.wiktextract_index import CachedWiktextractIndex
from okfbuild.sources.lsj_index import CachedLSJIndex
from okfbuild.sources.byzantine_lexicon import load_byzantine_forms
from okfbuild.sources.iecor_client import load_iecor_cognates

import eee_project as eee
from ancient_greek_backend_eee import AncientGreekBackend
from modern_greek_backend_eee import ModernGreekBackend

# Backend registration is the caller's responsibility, once per process
# (see eee_engine.py's own module docstring).
eee.register_backend("grc", AncientGreekBackend.for_period("epic"), backend="homeric")
eee.register_backend("grc", AncientGreekBackend.for_period("attic"), backend="attic")
eee.register_backend("el", ModernGreekBackend())

sources = SourceBundle(
    eee_engine=eee_engine,
    morpheus=MorpheusClient(cache_dir=Path("data/morpheus-cache")),
    # Ships in the sibling greek-inflexion-eee checkout, not this repo --
    # adjust the path to wherever yours lives.
    byzantine_forms=load_byzantine_forms(
        Path("../greek-inflexion-eee/src/greek_inflexion_eee/data/byzantine_verbs_lexicon.yaml")
    ),
    wiktextract=CachedWiktextractIndex(
        cache_dir=Path("data/wiktextract-cache"), jsonl_path=None, lang_code="el"
    ),
    lsj=CachedLSJIndex(cache_dir=Path("data/lsj-cache"), tei_xml_dir=None),
    wikipedia=wikipedia_client,
    iecor=load_iecor_cognates(Path("data/iecor/ancient_greek_cognates.tsv")),
)
```

**Build and write one concept file** (continues in the same session as the
`sources` wiring above -- both examples below need that `sources` object
to already exist, they don't redefine it):
```python
from okfbuild.concepts import lexical_entry
from okfbuild.okf import write

concept = lexical_entry.build(
    "νόστος", "noun", ["homeric", "attic", "byzantine", "modern"], sources,
    level=[], tags=[],
)
write(concept, Path("words/νόστος.md"))
```
Expect `write()` to return `True` (a new file, or content that changed) or
`False` (the file already had this exact content) -- both are success, it
never raises for a normal build. `concept` itself is a `ConceptFile`, not
yet written to disk until `write()` is called.

**Or run the full pipeline over one or more courses** (extracts vocabulary
from each course's TSVs, builds one Lexical Entry per lemma, prunes stale
`words/` files no longer touched) -- an alternative to the single-concept
example above, not a continuation of it, but it still needs the same
`sources` from the wiring step. `grammar/`, `culture/`, and `texts/` are
hand-authored, not built here -- see `templates/` and `uv run
greek-knowledge check`. Unlike the single-concept example, `out_dir` here
is not a safe default to point at this repo's own root: anything under
`out_dir/words` not touched by *this specific call* gets pruned (`status`
flipped to `deprecated`), including this repo's own real `words/`
content. Use a scratch directory, as below, unless you mean to regenerate
this repo's own tracked `words/` content and are passing every course the
real pilot run does:
```python
from okfbuild import pipeline

report = pipeline.run([Path("path/to/a/course")], Path("/tmp/okf-output"), sources)
print(report.written, report.unchanged, report.failed)
```
The reader takes the vocabulary files without a language label (`nouns.tsv`)
and skips their twins (`nouns_en.tsv`). Where a course labels every file, it
reads the `_ru` one (`nouns_ru.tsv`).

`Path(...)` does not expand a leading `~` to your home directory on its
own (that needs `Path(...).expanduser()`) -- a literal `~` in the string
is just a nonexistent directory named `~`, so course_paths silently finds
zero vocabulary files and `report` comes back `(0, 0, 0)` with nothing
written, no error raised, and `out_dir` never even created.

Expect `written + unchanged` to equal the course's total vocabulary size,
and `report.failed` to be `0` on a course with no coverage gaps -- if it's
not, `report.errors` has one string per failure, worth reading before
assuming the pipeline itself is broken (a handful of genuinely rare or
unattested words failing is expected on a large real course, not a bug --
see "Development" below for how large that number gets on this repo's own
two pilot courses).

To also fill morphology gaps via a real LLM, pass a `GapFillerConfig` as
`sources.llm_gap_filler` and a `gap_fill_cache_dir` to `run()` — see
[`okfbuild/gap_filler_pilot.py`](okfbuild/gap_filler_pilot.py)'s `run_gap_filler_pilot()` for the reference
wiring, and "Development" below for the paid-test gating this same
mechanism uses.

LSJ citations also get an inline `**[5th c. BC, Doric]**`-style period/
dialect marker when `sources.lsj_period_map` is set to an
`okfbuild.sources.lsj_periods.LSJPeriodMap`
(`LSJPeriodMap.build(tei_xml_dir, diorisis_catalog_path, cache_path)` —
needs the real LSJ dump and `data/diorisis/catalog.tsv`, the latter
already git-tracked in this repo). Optional: `None` (the default) still
renders every citation correctly, just without period tags — see
`tests/conftest.py`'s `real_source_bundle` fixture, which wires this the
same conditionally-available way it wires `lsj` itself, for the
reference wiring.


## Content model

Five OKF concept types, each one markdown file with YAML frontmatter:
**Lexical Entry** (one file per word, with a section per attested
historical period), **Grammatical Rule** (one file per documented
grammatical rule -- a synchronic paradigm/syntax rule scoped to one
period, or a period-to-period change), **Cultural Context** (one
file per person/theme/work), **Literary Text** (one file per
work/passage holding the original text itself), and **Literary
Translation** (one file per work/passage/language, gathering every
translator's rendering of that passage). Every claim in a Lexical Entry/Grammatical Rule/
Cultural Context file's body is footnote-cited back to a `sources[]`
frontmatter entry; a Literary Text or Literary Translation file instead
keeps plain provenance in `sources[]` and cites inline, via an
HTML-comment description line under each translator's `##` heading. Both Grammatical Rule and Cultural Context entries may
optionally carry a `dialect` field to annotate period-or-region-specific
usage; Cultural Context may additionally carry an optional `periods_spanned`
`{from, to}` mapping. Lexical Entry, Literary Text and Literary Translation are unaffected by these
additions. See [`okfbuild/okf.py`](okfbuild/okf.py) (added in section-02-okf-writer) for
the exact schema.

A concept file's own explanatory prose -- the narrative that states and
supports a claim -- is plain English. Citations (author names, book/video
titles, bibliographic entries) and quoted source texts (the actual Greek/
Russian/etc. original-language material being analyzed, translated, or
cited as a usage example) are exempt; that's also the only place
non-English script is expected to appear outside a headword itself.


## Sources

| Source | What it covers | Doc |
|---|---|---|
| EEE morphology engine (`eee_project`) | Homeric/Attic/Modern inflected forms, already installed | [`references/sources/eee-engine.md`](references/sources/eee-engine.md) |
| Morpheus | Classical/Koine Ancient Greek morphological analysis | [`references/sources/morpheus.md`](references/sources/morpheus.md) |
| Byzantine verb lexicon | Byzantine-period attested verb forms | [`references/sources/byzantine-lexicon.md`](references/sources/byzantine-lexicon.md) |
| LSJ (Liddell-Scott-Jones) | Classical Ancient Greek definitions/etymology | [`references/sources/lsj.md`](references/sources/lsj.md) |
| Wiktextract (kaikki.org) | Modern + Ancient Greek dictionary data | [`references/sources/wiktextract.md`](references/sources/wiktextract.md) |
| Wikipedia | Cultural/biographical context | [`references/sources/wikipedia.md`](references/sources/wikipedia.md) |
| Beekes' EDG | Indo-European etymology, word families (hand-curated, no bulk access) | [`references/sources/beekes.md`](references/sources/beekes.md) |
| Thesaurus Linguae Graecae (TLG) | Canonical Greek text library, Homer–Byzantine (subscription-only, not integrated; its older E texts are open through CLLG, next row) | [`references/sources/tlg.md`](references/sources/tlg.md) |
| CLLG (Corpus Liberatum Linguae Graecae) | The TLG E texts as TEI files, texts CC0, citation structure CC-BY 4.0 (opt-in and local-only: `greek-knowledge cllg`, no text committed) | [`references/sources/cllg.md`](references/sources/cllg.md) |
| Patrologia Graeca corpus (GREgORI/Calfa) | Late-antique/Byzantine Greek text, ~6M words, ~1% CER (not yet integrated) | [`references/sources/patrologia-graeca.md`](references/sources/patrologia-graeca.md) |
| ancientrome.ru | Greek author index + Dvoretsky Greek-Russian dictionary listing (finding aid); hosts V. V. Veresaev's Russian Odyssey as a bilingual page (Greek of Murray, 1919, beside it), the second host of the Veresaev text in `texts/odyssey/translations_ru.md` | [`references/sources/ancientrome-ru.md`](references/sources/ancientrome-ru.md) |
| Digital Encyclopedia of Atticism (DEA) | Atticist lexica — prescriptive "correct Attic usage" commentary (not integrated) | [`references/sources/atticism-eu.md`](references/sources/atticism-eu.md) |
| Grammar references (Kühner, Gildersleeve, Sobolevsky, Kozarzhevsky, Wolf, Chantraine) | Citation sources for Grammatical Rule entries (print works, not integrated) | [`references/sources/grammar-references.md`](references/sources/grammar-references.md) |
| CONSPECTVS GRAMMATICVS (Palaestra reference grammar) | Athenaze-referenced grammar handbook: paradigms, gender-assignment rules, and verb forms (Volumes I-III integrated) | [`references/sources/conspectus-grammaticus.md`](references/sources/conspectus-grammaticus.md) |
| Verb tenses in Hellenistic Koine and Modern Greek (ΑΤΤΙΚΙΣΤΑ) | Paradigm comparison (λύω) across Hellenistic Koine and Modern Greek with historical divergence notes (Telegram channel, integrated) | [`references/sources/atticist-koine-tenses.md`](references/sources/atticist-koine-tenses.md) |
| Athenaze: Introduzione al greco antico | Narrative-based introductory Ancient Greek course (Balme/Lawall/Miraglia/Bórri): Vol. I Ch. 1-2 pedagogical grammar framing/examples and cultural essays (integrated) | [`references/sources/athenaze.md`](references/sources/athenaze.md) |
| Thucydides, History of the Peloponnesian War | Primary contemporary account of the Peloponnesian War (431-404 BC); cited directly for the II.14 passage on rural Athenians' wartime relocation | [`references/sources/thucydides.md`](references/sources/thucydides.md) |
| Pseudo-Xenophon, Constitution of the Athenians | 5th-century-BC anti-democratic pamphlet ("the Old Oligarch"); cited directly for its I.10 remark on Athenian slaves and metics | [`references/sources/pseudo-xenophon.md`](references/sources/pseudo-xenophon.md) |
| Diorisis Ancient Greek Corpus | 820 works, per-word lemma/POS/morphology, TLG-numbered, CC BY-SA (catalog integrated for LSJ period mapping; full per-word morphology not yet integrated) | [`references/sources/diorisis.md`](references/sources/diorisis.md) |
| Homer/Odyssey scholarship | Commentaries on the *Odyssey* and the *Iliad*, books and papers on the ancient critics of Homer, on the Homeric question, the rhapsodes, the hexameter and Troy, and on Homer in Russia, in English, German and Russian (not integrated) | [`references/sources/homer-scholarship.md`](references/sources/homer-scholarship.md) |
| Greek alphabet origins | Papers on where, when and how the Greek alphabet began, with a table of the dates that they propose, from before 1050 BC to the 7th century BC (not integrated) | [`references/sources/greek-alphabet-origins.md`](references/sources/greek-alphabet-origins.md) |
| Aegean scripts before the alphabet | Papers and books on Cretan Hieroglyphic, Linear A, Linear B, Cypro-Minoan and the Cypriot syllabary; the proposals of single authors stand apart (not integrated) | [`references/sources/aegean-scripts.md`](references/sources/aegean-scripts.md) |
| Pre-Greek substrate overview (Hieber) | Blog/newsletter survey of ~1,000 non-IE Ancient Greek words (orientation citation, not integrated) | [`references/sources/pre-greek-substrate-overview.md`](references/sources/pre-greek-substrate-overview.md) |
| Verhasselt (2009), Pre-Greek substratum survey | Open-access literature review of Pre-Greek substrate scholarship (not integrated) | [`references/sources/verhasselt-pre-greek-substratum.md`](references/sources/verhasselt-pre-greek-substratum.md) |
| Pre-Greek toponyms dataset (Hieber) | Pre-Greek place names ranked by certainty (view-only, not integrated) | [`references/sources/pre-greek-toponyms.md`](references/sources/pre-greek-toponyms.md) |
| Leiden IE Etymological Dictionary Series (Brill) | ~12-volume IE-branch dictionary series incl. Beekes' Greek volume (subscription-only, not integrated beyond Beekes) | [`references/sources/leiden-ie-dictionary-series.md`](references/sources/leiden-ie-dictionary-series.md) |
| IE-CoR | Ancient Greek cognate sets + PIE roots, CC BY 4.0 CLDF data (integrated: 172-word etymology citation alongside Beekes) | [`references/sources/iecor.md`](references/sources/iecor.md) |
| CLARIN Virtual Language Observatory | Meta-catalog of ~975k language-resource records (discovery tool, not integrated) | [`references/sources/clarin-vlo.md`](references/sources/clarin-vlo.md) |
| European Language Grid catalogue | Meta-catalog of language resources/tools (discovery tool, not integrated) | [`references/sources/european-language-grid.md`](references/sources/european-language-grid.md) |
| Greek For Euclid (Calvert) | 26-lesson course on mathematical Greek for reading Euclid's *Elements* (legacy SPIonic font, not integrated) | [`references/sources/greek-for-euclid.md`](references/sources/greek-for-euclid.md) |
| Textkit | Open CC BY-SA library of 180+ public-domain Ancient Greek/Latin textbooks (PDFs, not integrated) | [`references/sources/textkit.md`](references/sources/textkit.md) |
| Links Galore (free scans of classical text series) | Index of free scans (Internet Archive, HathiTrust, Google Books) of the Loeb, Teubner, Oxford and Budé volumes and more, incl. Murray's Loeb Odyssey and Allen's Oxford text (links only, not integrated) | [`references/sources/links-galore.md`](references/sources/links-galore.md) |
| Irby (2017), scientific-Greek reading anthology | Annotated Greek passages across 8+ scientific disciplines incl. an Euclid excerpt, CC BY 3.0 (not integrated) | [`references/sources/irby-scientific-greek.md`](references/sources/irby-scientific-greek.md) |
| Ancient-author abbreviation lists (LSJ, OCD) | Citation-abbreviation convention for ancient authors and works; the OCD list is reachable only via the Wayback Machine (reference lists, not integrated) | [`references/sources/author-abbreviations.md`](references/sources/author-abbreviations.md) |
| arXiv Complete Corpus (Hugging Face) | Snapshot of ~3.1M arXiv papers (metadata, LaTeX, PDFs; ~16 TB, per-paper licences; not Greek-specific, not integrated) | [`references/sources/arxiv-complete-corpus.md`](references/sources/arxiv-complete-corpus.md) |
| ΕΙΔΟΣ picture vocabulary (Crowell) | Illustrated Ancient Greek vocabulary with a LaTeX glossary, CC-BY-SA (not integrated) | [`references/sources/eidos-picture-vocabulary.md`](references/sources/eidos-picture-vocabulary.md) |
| brekekeks.ru (*Frogs* reader) | Russian reader of Aristophanes' *Frogs*: Greek text, commentaries, scholia, dictionary and music; most works it names are not integrated | [`references/sources/brekekeks-ru.md`](references/sources/brekekeks-ru.md) |
| Smyth, *A Greek Grammar for Colleges* | The standard English reference grammar of Ancient Greek, cited by paragraph number; open HTML copy by Alpheios, CC BY-NC-SA (cited in three grammar notes, no client yet) | [`references/sources/smyth.md`](references/sources/smyth.md) |
| Dickinson College Commentaries (Monro, Goodell) | Two grammars as web pages: Monro on the Homeric dialect, Goodell on Attic Greek (both CC BY-SA, not integrated) | [`references/sources/dickinson-college-commentaries.md`](references/sources/dickinson-college-commentaries.md) |
| Logeion | Search in many Ancient Greek dictionaries at once (read by hand, not integrated) | [`references/sources/logeion.md`](references/sources/logeion.md) |
| Wiktionary inflection tables (live pages) | Declension and conjugation tables, Ancient and Modern Greek: how to read them and their known limits (outside check, not integrated) | [`references/sources/wiktionary-tables.md`](references/sources/wiktionary-tables.md) |
| UniMorph | Inflection tables taken from Wiktionary: 2,431 Ancient Greek and 11,906 Modern Greek lemmas, with a list of known faults (used through `unimorph-backend-eee`, not integrated here) | [`references/sources/unimorph.md`](references/sources/unimorph.md) |
| Triantafyllidis dictionary (ΛΚΝ) | Dictionary of Standard Modern Greek with an inflection paradigm for each headword (outside check, not integrated) | [`references/sources/triantafyllidis-dictionary.md`](references/sources/triantafyllidis-dictionary.md) |
| Academy of Athens dictionary (Χρηστικό Λεξικό) | Modern Greek usage, about 75,500 entries and phrases (outside check, not integrated) | [`references/sources/academy-of-athens-dictionary.md`](references/sources/academy-of-athens-dictionary.md) |
| Grammars of Ancient Greek by period | Which grammar to open for Mycenaean, Homer, the dialects, Attic, the Koine, Byzantine and early modern Greek; a table of 29 topics with the paragraphs in Monro, Buck, Smyth, Blass and Jannaris; the chapters of the two Greek school books on Attic (not integrated) | [`references/sources/ancient-greek-grammars.md`](references/sources/ancient-greek-grammars.md) |
| Grammars of Modern Greek | Two school grammars as web pages with a table of chapters by topic, the grammars of Triantafyllidis and Tsolakis (PDF), texts that are free to copy, the main printed grammars (not integrated) | [`references/sources/modern-greek-grammars.md`](references/sources/modern-greek-grammars.md) |
| Textbooks of Modern Greek | The units of *Ελληνικά Α΄* and *Ελληνικά Β΄*, the two books behind the Modern Greek grammar notes, with our notes and lessons for each unit; the units of *ΚΛΙΚ στα ελληνικά*; other courses, one of them free to copy; two school dictionaries (not integrated) | [`references/sources/modern-greek-textbooks.md`](references/sources/modern-greek-textbooks.md) |
| Greek language exams of the ΚΕΓ, levels A2 and B1 | Where the official tests are, what the eight online tests are about, what the readability tool counts, the form of the papers, the themes of 2015 to 2018 beside the textbook units, a grammar table that shows which notes are missing, the share of exam words in the textbooks (not integrated) | [`references/sources/greek-language-exams-a2-b1.md`](references/sources/greek-language-exams-a2-b1.md) |
| Sites with Modern Greek verb forms | Smaller sites with verb tables or advice, and what each one is worth (not integrated) | [`references/sources/modern-greek-verb-sites.md`](references/sources/modern-greek-verb-sites.md) |
| Svarna (corpus of Modern Greek) | Search for a word form in more than 470 million words of Modern Greek, in literature and in dialect texts, without a login; what a count proves; the Hellenic National Corpus (outside check, not integrated) | [`references/sources/svarna.md`](references/sources/svarna.md) |
| Textbooks and exercises for Ancient Greek | Courses and exercise books in Russian, English and Italian, two of them free to read, a check of one table of forms against our engine, pronunciation, large works on syntax and the verb, three short guides in Russian, three texts of Basil of Caesarea with a Russian translation (not integrated) | [`references/sources/ancient-greek-textbooks.md`](references/sources/ancient-greek-textbooks.md) |
| Editions of the *Poetics* and the *Cyropaedia* | Editions, commentaries and studies for Aristotle's *Poetics* and Xenophon's *Cyropaedia*, a paper on the *Anabasis* (not integrated) | [`references/sources/aristotle-xenophon-editions.md`](references/sources/aristotle-xenophon-editions.md) |
| Textbooks behind the Ancient Greek engine (Pratt, Keller/Russell, Dik) | The works whose words and paradigms the first lexicons of `greek-inflexion-eee` hold | [`references/sources/engine-textbooks.md`](references/sources/engine-textbooks.md) |
| History of the term πτῶσις | Four modern studies of the ancient notion of grammatical case (not integrated) | [`references/sources/grammatical-case-history.md`](references/sources/grammatical-case-history.md) |
| *Antigone*, an open journal of Classics | Free articles in English for a wide public: accents, metre, pronunciation, Homer (with a new article on where Ithaca was), music; the works of David Butterfield that touch Greek (not integrated) | [`references/sources/antigone-journal.md`](references/sources/antigone-journal.md) |
| Further resources | Smaller finds: Ancient Greek WordNet, LSJ wiki, a language model for the gaps in papyri, oral-formulaic studies, translations of the *Odyssey*, Cavafy archive, religion and magic, inscriptions and curse tablets of the Black Sea, Plato and the counting of words in Greek prose, Greek studies in Russia, dictionaries of Modern Greek, Vasmer (links only) | [`references/sources/further-resources.md`](references/sources/further-resources.md) |


## Licence

The code and the notes written for this project are under Apache 2.0 ([`LICENSE`](LICENSE)).
Text and data taken from other sources keep the licence of their source, and Apache 2.0 does not apply to them.

| Source | Licence | Where it is in this repository |
|---|---|---|
| LSJ, from the [Perseus Digital Library](https://github.com/PerseusDL/lexica) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | LSJ quotations and glosses in `words/`, `data/lsj-cache/`, `data/lsj-gloss-cache/` |
| Wiktextract (kaikki.org), from Wiktionary | CC BY-SA and GFDL | glosses in `words/`, `data/wiktextract-cache/` |
| Diorisis Ancient Greek Corpus | CC BY-SA 3.0 (US) | `data/diorisis/catalog.tsv` |
| IE-CoR | CC BY 4.0 | cognates in `words/`, `data/iecor/` |

Changes from the LSJ original: Beta Code is converted to Unicode Greek, the TEI markup is removed,
and marks for period and dialect are added to citations.

For the other sources, see the note on each one in [`references/sources/`](references/sources/).


## Development

`make all` runs the whole pre-commit routine -- `ruff check`, `greek-knowledge check` (including the
verification records) and the tests that need no network; `make help` lists the individual goals
(`lint`, `validate`, `check`, `test`).

```bash
uv sync --dev
uv run pytest
```

If `uv sync --dev` alone doesn't populate `pytest` into the venv, fall
back to:
```bash
uv run --all-extras --dev python -m pytest
```

`uv run pytest` with no flags also runs the pilot's real acceptance suite
(`tests/test_pilot_acceptance.py`, marked `integration`) — it needs a
sibling `created_with_eee` checkout and live network access (Perseids
Morpheus, Wikipedia). It runs the real pipeline against the real course
content, but **writes into a scratch directory, never this repo's own
tracked `words/`** — no `pytest` invocation, with or without markers, can
change tracked corpus content. To actually regenerate it, use the CLI
instead:
```bash
uv run greek-knowledge regenerate --write
```
`--write` is mandatory (bare `regenerate` refuses and exits 1) — this is
the one command in this codebase that regenerates tracked `words/` content,
so it's never a side effect of anything else, including tests (`grammar/`,
`culture/`, and `texts/` are hand-authored and only ever change when a
human/Claude edits them directly, `uv run greek-knowledge check --fix`
mechanically normalizes one, or `verify` pins a verification record to
one — see [`templates/README.md`](templates/README.md)). Review
the resulting `git diff` before committing, same as any other pilot
regen. A downloaded Wiktextract dump
(`data/wiktextract/README.md`) is only needed the first time, or when a
course adds a lemma not already in `data/wiktextract-cache/` (git-tracked,
covers everything the current pilot's 2 courses use) — with a warm cache,
a run takes seconds; a cold one (resolving new lemmas against the full raw
dump) takes several minutes. For a fast unit-test-only run:
```bash
uv run pytest -m "not integration"
```
To run only the pilot acceptance suite:
```bash
uv run pytest -m integration
```

Some tests under `integration` additionally call a real, billed LLM API
and are further gated behind their own `paid_llm_api` marker — running
them requires all of: the `--run-paid-llm-tests` flag, a real API key set
in the environment variable the test names, AND
`GREEK_KNOWLEDGE_RUN_PAID_LLM_TESTS=1` set exactly (not `"0"`/`"true"`/
anything else). Any one of these missing causes a clean skip, never a
silent real charge:
```bash
uv run pytest --run-paid-llm-tests -m "integration and paid_llm_api"
```
The one such test today (`tests/test_gap_filler_pilot.py`) reads its API key
from `GREEK_KNOWLEDGE_OPENROUTER_API_KEY` — a real
[OpenRouter](https://openrouter.ai/) key, used to query two models
(`openai/gpt-4o-mini`, `anthropic/claude-3.5-haiku`) through one endpoint. It
does not attempt full completion of a course scan — a real, zero-cost
measurement found that needs on the order of 90,000 real LLM requests, far
more than any single run should attempt. Instead it verifies the mechanism
cheaply (a handful of real requests): a small real budget stops the run
cleanly, its cache is preserved, and a second real run against that cache
genuinely resumes. Output goes to an isolated `tmp_path`, discarded after the
test.

To actually (re)generate real content with the gap-filler, run it directly —
`okfbuild.gap_filler_pilot.run_gap_filler_pilot()` — rather than via this
test. Output goes to the gitignored `build/gap-filler-pilot/`, never the
tracked `words/`/`grammar`/`culture` trees — review and selectively copy from
there by hand.
