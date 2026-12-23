<!--
Template for a new words/<lemma>.md file.

words/ is normally pipeline-generated -- `uv run greek-knowledge regenerate
--write` builds one Lexical Entry per lemma found in a course's vocabulary
TSV, querying every real source (LSJ, Wiktextract, Morpheus, IE-CoR...)
automatically. Reach for this template only for the rare manual/edge case:
a word worth an entry that isn't in any course's vocabulary TSV, or one
needing curated enrichment regenerate has no field for (see
okfbuild/pilot_content.py's enrich_nostos_with_beekes for a real example
of the latter -- a Beekes etymology citation).

1. Copy this file to words/<lemma>.md.
2. Replace every <PLACEHOLDER> below. periods: lists which of
   homeric/attic/koine/byzantine/modern this lemma is attested in --
   normally regenerate discovers this per-source; fill in only what
   you've actually verified.
3. Set protected: true (below) -- a manually-added lemma is never in any
   course's vocabulary TSV, so pipeline.run()'s pruning step would
   otherwise mark it deprecated again the very next time anyone runs
   `regenerate --write`, no matter how recently it was added.
4. Run `uv run greek-knowledge check words/<lemma>.md` to validate it (or
   with no arguments to check everything, words/ included).
-->
---
type: Lexical Entry
title: <lemma>
description: <English LSJ gloss with a capital and a full stop, or Lexical entry for <lemma>. when there is none>
tags: []
level: []
sources:
- id: <source-id>
  resource: <file path, URL, or citation>
  title: <source title>
  author: <source author>
generated:
  by: human
  at: '<ISO 8601 timestamp, e.g. 2026-09-16T00:00:00+00:00>'
lemma: <lemma>
periods:
- <homeric | attic | koine | byzantine | modern>
protected: true
status: draft
verified: []
---
## <Period, e.g. Modern>

<Body prose: attested forms, glosses, etymology -- cite every real claim
with a [^source-id] matching an id from sources: above.>[^source-id]
