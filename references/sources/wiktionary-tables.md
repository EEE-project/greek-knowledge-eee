# Wiktionary inflection tables (live pages)

The declension and conjugation tables on the pages of the English and the
Greek Wiktionary. The dumps of the same pages, already parsed, are a
source of their own: see
[`references/sources/wiktextract.md`](wiktextract.md).
Open the live page when one table must be read as a reader sees it, with
its title, its dialect and its notes.

- Ancient Greek, English Wiktionary: the section "Declension" of a word.
  Overviews: [first](https://en.wiktionary.org/wiki/Appendix:Ancient_Greek_first_declension),
  [second](https://en.wiktionary.org/wiki/Appendix:Ancient_Greek_second_declension)
  and [third declension](https://en.wiktionary.org/wiki/Appendix:Ancient_Greek_third_declension).
- Modern Greek, English Wiktionary: the section "Conjugation" of a verb.
  Overview: [Greek verbs](https://en.wiktionary.org/wiki/Appendix:Greek_verbs).
- Modern Greek, Greek Wiktionary (`el.wiktionary.org`): the section
  «Κλίση» of a word.

**Licence:** CC BY-SA.

## How to read the tables

- **A template makes the Ancient Greek table.** The editor gives the
  nominative and the genitive singular, and a module makes the other
  forms ([`grc-ndecl`](https://en.wiktionary.org/wiki/Template:grc-ndecl/documentation)).
  A form in the table is therefore the result of a rule. It is not proof
  that a text has the form.
- **One page can have several tables**, one for each dialect or period.
  The title of the table names it. Take the Attic table for Attic forms.
- **The brackets in the Modern Greek verb tables have a meaning.** The
  notes of the table say: `(…)` optional or informal, `[…]` rare, `{…}`
  learned, archaic. Several forms stand in the order of their frequency.
- **The columns of a Modern Greek verb table in the English Wiktionary
  depend on the verb.** The first row names the voices. A verb with both
  voices has four columns, two aspects for each voice. A verb with only
  the passive voice (ερωτεύομαι) or only the active voice (μπαίνω) has
  two. A script must read the first row before it takes a cell by its
  number.
- **A dash in a Modern Greek verb table of the English Wiktionary can
  come from the template.** The template prints it when the editor gave
  no value, for example for the passive imperative of φαίνομαι. Then it
  says nothing about the verb. Only the source of the page shows a dash
  that an editor typed (`p-impv-ps=—`).
- **A script must wait between requests.** Without a pause the site
  answers 429. For the source of the pages, up to 50 titles in one
  request, a pause of 5 seconds was enough. For rendered pages it took
  8 to 9 seconds (2026-12-27).

## Known limits

- The vocative singular of the 3rd declension is not reliable. Compare it
  with Smyth §248-§249: see
  [`references/sources/smyth.md`](smyth.md).
- A Greek word in a table can hold a Latin letter that looks like a Greek
  one. The passive forms of αναγορεύω have a Latin "v" for the first ν
  (English Wiktionary, 2026-12-26). A script that compares forms must
  look at the letters.
- The Greek Wiktionary lists passive imperatives that other sources do
  not have. Compare them with a dictionary: see
  [`references/sources/triantafyllidis-dictionary.md`](triantafyllidis-dictionary.md)
  and
  [`references/sources/academy-of-athens-dictionary.md`](academy-of-athens-dictionary.md).

**Status: not integrated.** Read by hand or by a one-time script to check
the forms of the EEE engines.
