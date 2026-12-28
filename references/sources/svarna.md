# Svarna, a searchable corpus of Modern Greek

[Svarna](https://greek-corpus-workbench.wonderfulhill-e1c9f1a0.westeurope.azurecontainerapps.io/)
is a free web tool that searches many collections of Greek texts at once.
It needs no login. It answers the question that a dictionary leaves open:
does anybody use this form, and in what kind of text?

- **Author:** Stergios Chatzikyriakidis, University of Crete.
- **Paper:** ["Svarna: An Open Corpus Workbench for Modern Greek"](https://arxiv.org/abs/2607.00970),
  arXiv 2607.00970, version 5 of 9 July 2026, CC BY 4.0.
- **Code:** [SVARNA_CORPUS_APP](https://github.com/StergiosCha/SVARNA_CORPUS_APP),
  MIT licence. The licence is for the code. Each collection of texts keeps
  its own terms.

## What it holds

The page offers three databases. The sizes come from the statistics of the
page itself, read on 2026-12-26. The README of the code gives older and
smaller numbers. The paper counts five databases with more than 507
million words: it also has texts from social media, which the page does
not offer, and it lists the historical texts apart.

| Database | Size | What is in it |
|:--|:--|:--|
| `corpus` | 26.5 million sentences, 473 million words | 16 collections: web pages (CC-100, ParaCrawl, CCAligned), Wikipedia, news (Leipzig), minutes of the Greek and the European Parliament, EU books, film subtitles |
| `literature` | 1.9 million sentences, 26.6 million words | Books of Project Gutenberg in Modern Greek and in Katharevousa, poems of 1920-1940, texts for children. **Also 8.1 million words of Ancient Greek.** |
| `dialectal` | 0.5 million sentences, 6.3 million words | Cretan, Cypriot, Pontic, Tsakonian, Griko, the dialects of the north, of the Ionian islands and of Mani, and Katharevousa |

## How to search

- Search for a **form**, not for a dictionary word. The page does not join
  the forms of one verb.
- Several words together are a phrase.
- The accent counts, a capital letter does not. A word at the start of a
  sentence and a name look the same.
- The tab for frequency shows how many sentences of each collection have
  the form. The search shows the sentences.

## Limits

- **Read the sentences before you trust a number.** A form can be a name,
  a noun or a spelling mistake.
- **The collections overlap.** Wikipedia stands in several of them, so one
  sentence can count more than once. Subtitle lines repeat.
- **Web pages can hold translations by a machine.** A form that stands only
  in ParaCrawl or CCAligned proves little.
- **A low number is weak evidence.** A rare verb has few sentences in all
  its forms. Compare with a form of the same verb that is not in doubt.
- **A hit in `literature` or `dialectal` is not Standard Modern Greek** by
  itself. Look at the collection first.

So a dictionary with a table decides first:
[`references/sources/triantafyllidis-dictionary.md`](triantafyllidis-dictionary.md),
[`references/sources/wiktionary-tables.md`](wiktionary-tables.md).

## Another corpus

The [Hellenic National Corpus](https://hnc.ilsp.gr/) (Εθνικός Θησαυρός
Ελληνικής Γλώσσας, ΕΘΕΓ) of the Institute for Language and Speech
Processing (Athena Research Center) has almost 97 million words of
written Greek. It can search for a dictionary word and for a part of
speech too. A visitor has only the search. All other tools need a
registration, which is free for research since June 2020. A part of
100,000 words, corrected by a linguist, is free at CLARIN:EL. We have not
used this corpus yet.

**Status: not integrated.** Read on 2026-12-26: the paper, the page and its
statistics, and the start page of the Hellenic National Corpus. We use
Svarna by hand, to check single verb forms of `modern-greek-inflexion-eee`.
