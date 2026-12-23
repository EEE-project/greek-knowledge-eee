"""Assembles a Literary Translation ConceptFile from already-known,
hand-sourced text -- unlike lexical_entry, there is no live source to
query: the human-translated text itself is the source. Still used by
scripts/populate_odyssey_texts.py; a newly-added work is hand-authored
directly instead (see templates/literary-translation.md). Callers pass in
the exact body (already in eee.parse_stanza_translations()-compatible
format -- see okfbuild/okf.py's render() docstring on why the body format
is untouched here) and the Source list for both the translators and the
Greek edition(s) referenced.
"""

from okfbuild.concepts import GENERATED_BY
from okfbuild.okf import ConceptFile, Source


def build(
    work: str,
    author: str,
    passage: str,
    language: str,
    translators: list[str],
    body: str,
    sources: list[Source],
    level: list[str] | None = None,
    tags: list[str] | None = None,
    description: str | None = None,
) -> ConceptFile:
    """Assemble a Literary Translation entry.

    author is the work's writer, not a translator or an editor: `query --author` matches it.

    body must already be in parse_stanza_translations()-compatible shape:
    `## <translator>` sections, each with an optional `<!-- **desc** -->`
    line and `### <ref>` stanza headings -- unchanged from how
    created_with_eee's translations_{lang}.md files are already written.

    `description` defaults to a plain auto-generated summary; pass one
    explicitly when translators include citation-only (not reproduced)
    entries that need their own copyright/attribution note.
    """
    return ConceptFile(
        type="Literary Translation",
        title=f"{work} ({passage}) — {language} translations",
        description=description or f"{language} translations of {work} {passage}: {', '.join(translators)}.",
        tags=tags or [],
        level=level or [],
        sources=sources,
        generated_by=GENERATED_BY,
        body=body,
        extra_frontmatter={
            "work": work,
            "author": author,
            "passage": passage,
            "language": language,
            "translators": translators,
        },
    )
