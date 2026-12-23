<!--
Template for a new culture/<topic-id>.md file.

1. Copy this file to culture/<topic-id>.md (kebab-case, matching `title:`).
2. Replace every <PLACEHOLDER> below, remove this comment block, and write
   the body -- real claims, each backed by a [^source-id] citation to one
   of the sources: entries below it. A Wikipedia summary is just an
   ordinary source now (see the second sources: entry below) -- look one
   up and cite it like any other, there's no automatic fetch anymore.
3. Run `uv run greek-knowledge check` (add --fix to let it normalize the
   frontmatter/footnote-definitions block for you -- it never touches
   your prose or your sources: list).
4. Do not write `author_data:` or `work_data:` yourself. `check --fix` adds them from the tables, as `data/okf-scheme.yaml` says: `author_data` when `author:` names an ancient writer, and `work_data` when `work:` names a work that `data/works.tsv` lists. The block gives the date the work's source was retrieved.
5. Set `periods_spanned` to the periods the topic falls in: `from` is the first, `to` the last (each one of homeric, attic, koine, byzantine, modern; the same value twice for one period). Write it even when the exact date is not known: `greek-knowledge query --period` finds the note by it.

Every sources: entry must be cited at least once via [^id] in the body,
and every [^id] in the body must have a matching sources: entry --
okfbuild/check.py enforces both directions. The footnote-definitions
block at the bottom is mechanical -- `check --fix` derives it from
sources: for you; don't hand-maintain it.
-->
---
type: Cultural Context
title: <topic-id, e.g. peloponnesian-war-setting>
description: '<one sentence: what this topic covers>'
author: <the writer of the work this topic is about, e.g. Aristophanes; delete this line when the topic is not about one writer's work>
work: <the title of the work this topic is about, e.g. Frogs, or a list such as [Iliad, Odyssey]; delete this line when the topic is not about one work>
tags:
- <e.g. history>
- <e.g. athens>
level:
- <beginner | B1 | advanced>
sources:
- id: <source-id>
  resource: <file path, URL, or a citation like "Thucydides, II.14">
  title: <source title>
  author: <source author>
- id: wikipedia
  resource: <https://en.wikipedia.org/wiki/...>
  title: <Wikipedia article title>
  author: Wikipedia
generated:
  by: human
  at: '<ISO 8601 timestamp, e.g. 2026-09-16T00:00:00+00:00>'
related_words:
- <lemma this topic connects to, or remove the list to leave it empty>
related_lessons:
- <course/lesson-slug this topic connects to, or remove the list to leave it empty>
dialect: []
periods_spanned:
  from: <homeric | attic | koine | byzantine | modern>
  to: <homeric | attic | koine | byzantine | modern>
status: draft
verified: []
---
## <A short, descriptive heading>

<Body prose, in one or more `##`-headed sections. Cite every real claim
with a [^source-id] matching an id from sources: above.>[^source-id]
