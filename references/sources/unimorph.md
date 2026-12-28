# UniMorph (Ancient and Modern Greek tables)

UniMorph (<https://unimorph.github.io/>) gives inflection tables of many
languages in one format: one line for each form, with the lemma, the form
and a tag. The data come from Wiktionary tables.

| Data set | Lines | Lemmas | Repository |
|:--|:--|:--|:--|
| Ancient Greek (`grc`) | 41,593 | 2,431 | <https://github.com/unimorph/grc> |
| Modern Greek (`ell`) | 199,763 | 11,906 | <https://github.com/unimorph/ell> |

The numbers are the ones on the UniMorph site on 2026-12-26.

**Licence:** CC BY-SA 3.0 (the README of each repository).

`unimorph-backend-eee` ships both files, so no download is needed:
`src/unimorph_backend_eee/data/grc.tsv` and `ell.tsv`.

## What it is good for

A test of many nouns at once. About 2,200 Ancient Greek nouns have a
table with all cases in the singular, the dual and the plural. A set of
declension rules can be measured against them in a few seconds.

## Known faults of the Ancient Greek nouns

Do not use a single cell as proof. Checked on 2026-12-26 against Smyth
([`references/sources/smyth.md`](smyth.md)) and Morpheus
([`references/sources/morpheus.md`](morpheus.md)):

- **Vocative of the masculines in -της:** 35 of 135 tables end in -η.
  Smyth §226 has a short -α (`πολῖτα`, `κριτά`).
- **Vocative of the 3rd declension:** nouns of one class get different
  results. Some have the bare stem, some the nominative.
- **Gender:** `νῆσος`, `εἰκών` and `νέκταρ` are marked masculine,
  `δελφίς` feminine and `δόσις` neuter. Morpheus has `νῆσος`, `εἰκών` and
  `δόσις` feminine, `δελφίς` masculine and `νέκταρ` neuter.
- **Mixed dialects in one table:** some nouns have Epic and Attic forms
  side by side with no mark, for example `θυγάτηρ` and `γυνή`.
- **Shifted rows:** in the table of `ὄνομα` the genitive cells hold the
  words "Singular", "Dual" and "Plural", the dative cells hold the
  nominative, and the accusative cells hold the genitive.

The same data also stand, newer and with the dialect of each table, in
the Wiktionary pages themselves: see
[`references/sources/wiktionary-tables.md`](wiktionary-tables.md).

**Status: not integrated here.** `eee-project` can use it through
`unimorph-backend-eee`. This knowledge base does not take forms from it.
