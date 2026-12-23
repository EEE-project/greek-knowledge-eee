"""OKF (Open Knowledge Format) markdown serialization and disk I/O.

The single shared module every concept-type builder and the pipeline
orchestrator use to assemble a concept's frontmatter/body into OKF-format
markdown and write it to disk correctly.
"""

import functools
import hashlib
import os
import re
from dataclasses import dataclass, field, replace
from datetime import datetime, timezone
from pathlib import Path

import yaml

from okfbuild import ancient_authors, works

CONCEPT_TYPES = {"Lexical Entry", "Grammatical Rule", "Cultural Context", "Literary Translation", "Literary Text"}

SCHEME = Path(__file__).resolve().parent.parent / "data" / "okf-scheme.yaml"
# The metadata sources the scheme names: each one's lookup finds a row by a name a note gives.
_SOURCES = {"ancient-authors": ancient_authors.row, "works": works.row}

_COMMON_FIELDS = ("title", "description", "tags", "level", "sources", "generated", "status")

# Every concept builder's own module docstring documents the same
# contract: body strings contain ONLY inline [^id] references, never
# [^id]: definition lines (render(), below, generates those). Every real
# id in this project is a lowercase kebab-case slug (verified against
# every id: actually used across words/grammar/culture/texts), so the
# pattern is deliberately restricted to that shape -- not "anything
# [^...]-shaped" -- specifically so an incidental [^...]-shaped substring
# sitting in raw, un-escaped source prose (e.g. a dictionary source's own
# editorial bracket-and-caret notation, which is never slug-shaped) can't
# be mistaken for a genuine citation the same way a real, if typo'd, id
# still would be.
_FOOTNOTE_REF_RE = re.compile(r"\[\^([a-z][a-z0-9-]*)\]")
_FOOTNOTE_DEF_LINE_RE = re.compile(r"^\[\^[^\]]+\]:.*\n?", re.MULTILINE)


def referenced_footnote_ids(body: str) -> set[str]:
    """IDs genuinely cited via [^id] somewhere in `body`, ignoring any
    [^id]: ... definition lines (their own leading [^id] would otherwise
    also match). Shared by render() below and okfbuild/check.py, which
    both need this exact "real inline citation" notion."""
    return set(_FOOTNOTE_REF_RE.findall(_FOOTNOTE_DEF_LINE_RE.sub("", body)))


@dataclass
class Source:
    id: str
    resource: str
    title: str
    author: str


@dataclass
class ConceptFile:
    """In-memory representation of one OKF concept file, before serialization."""

    type: str
    title: str
    description: str
    tags: list[str]
    level: list[str]
    sources: list[Source]
    generated_by: str
    body: str  # already-formatted markdown body, footnotes included
    extra_frontmatter: dict  # type-specific fields (lemma/periods, periods_spanned, related_words/related_lessons)
    verified: list = field(default_factory=list)  # verification records, see current_verification()


def body_digest(body: str) -> str:
    """SHA-256 of a concept's body (footnote definitions included), ignoring
    trailing newlines -- the fingerprint a verification record is pinned to."""
    return hashlib.sha256(body.rstrip("\n").encode("utf-8")).hexdigest()


def current_verification(concept: ConceptFile) -> dict | None:
    """The `verified:` entry pinned to exactly this text of `concept`, or
    None. An entry whose body_sha256 no longer matches (the text was edited
    after it was recorded) does not count, so a rule changed since its
    review stops being verified."""
    if not isinstance(concept.verified, list):
        return None
    digest = body_digest(concept.body)
    for entry in concept.verified:
        if isinstance(entry, dict) and entry.get("body_sha256") == digest:
            return entry
    return None


def validate_frontmatter(frontmatter: dict) -> None:
    """Validate an assembled frontmatter dict against this project's OKF schema.

    Raises ValueError on any violation. Does not attempt live cross-reference
    checks (e.g. that related_words entries actually exist as files) — this
    is a shape/schema check only.
    """
    concept_type = frontmatter.get("type")
    if concept_type not in CONCEPT_TYPES:
        raise ValueError(f"type must be one of {sorted(CONCEPT_TYPES)}, got {concept_type!r}")

    for key in _COMMON_FIELDS:
        if key not in frontmatter:
            raise ValueError(f"missing required field: {key}")

    generated = frontmatter["generated"]
    if not isinstance(generated, dict) or "by" not in generated or "at" not in generated:
        raise ValueError("generated must be a mapping with 'by' and 'at' keys")

    level = frontmatter["level"]
    if not isinstance(level, list):
        raise ValueError(f"level must be a list, got {type(level).__name__}")

    verified = frontmatter.get("verified", [])
    if not isinstance(verified, list):
        raise ValueError(f"verified must be a list, got {type(verified).__name__}")

    if concept_type == "Lexical Entry":
        if "lemma" not in frontmatter or "periods" not in frontmatter:
            raise ValueError("Lexical Entry requires 'lemma' and 'periods'")
    elif concept_type == "Grammatical Rule":
        periods_spanned = frontmatter.get("periods_spanned")
        if not isinstance(periods_spanned, dict) or "from" not in periods_spanned or "to" not in periods_spanned:
            raise ValueError("Grammatical Rule requires periods_spanned as a {from, to} mapping, not a list")
    elif concept_type == "Cultural Context":
        if "related_words" not in frontmatter or "related_lessons" not in frontmatter:
            raise ValueError("Cultural Context requires 'related_words' and 'related_lessons'")
    elif concept_type == "Literary Translation":
        missing = [k for k in ("author", "work", "passage", "language", "translators") if k not in frontmatter]
        if missing:
            raise ValueError(f"Literary Translation requires {missing}")
    elif concept_type == "Literary Text":
        missing = [k for k in ("author", "work", "passage", "language") if k not in frontmatter]
        if missing:
            raise ValueError(f"Literary Text requires {missing}")


def _find_repo_root(start: Path) -> Path | None:
    """Walk upward from `start` looking for this repo's own marker
    (`pyproject.toml`), or None if none is found before the filesystem
    root -- e.g. a test writing to a bare tmp_path with no such marker."""
    for directory in (start, *start.parents):
        if (directory / "pyproject.toml").is_file():
            return directory
    return None


def _internal_link_target(resource: str, repo_root: Path) -> Path | None:
    """The real file `resource` names, if it is a same-repo citation worth
    linking: not an external URL, not an absolute path (a private path on
    one machine, e.g. a local lecture copy, never resolvable for anyone
    else or in the repo's own published rendering), and it actually exists
    under `repo_root` (a relative-looking path can still point outside this
    repo, e.g. `lectures/...` course materials this repo doesn't track)."""
    if resource.startswith(("http://", "https://", "/")):
        return None
    candidate = (repo_root / resource).resolve()
    if candidate.is_file() and candidate.is_relative_to(repo_root.resolve()):
        return candidate
    return None


def _footnote_resource_text(source: Source, path: Path | None) -> str:
    """The `(resource)` -- or, for a citation this render() can verify
    points at a real file in the same repo as `path`, a clickable
    `([resource](relative/link))` -- for one footnote-definition line.
    `path` is the concept file being rendered; linking is opt-in (None by
    default) so every path-less render() call keeps its exact prior text."""
    if path is not None:
        repo_root = _find_repo_root(path.parent)
        if repo_root is not None:
            target = _internal_link_target(source.resource, repo_root)
            if target is not None:
                relative = os.path.relpath(target, start=path.parent)
                return f"[{source.resource}]({relative})"
    return source.resource


@functools.cache
def scheme() -> dict[str, dict]:
    """The mappings of data/okf-scheme.yaml, by the field each one fills, checked for known sources and concept types."""
    mappings = yaml.safe_load(SCHEME.read_text(encoding="utf-8"))["mappings"]
    for field_name, mapping in mappings.items():
        if mapping["from"] not in _SOURCES:
            raise ValueError(f"mapping {field_name!r} names an unknown source {mapping['from']!r}")
        unknown = set(mapping["types"]) - CONCEPT_TYPES
        if unknown:
            raise ValueError(f"mapping {field_name!r} names unknown concept types {sorted(unknown)}")
    return mappings


def mapping_fields(selection: str) -> list[str]:
    """The generated fields a selection names: `auto` is all of them, `off` none, a comma-separated list its own names."""
    if selection == "auto":
        return list(scheme())
    if selection == "off":
        return []
    names = [name.strip() for name in selection.split(",") if name.strip()]
    unknown = [name for name in names if name not in scheme()]
    if not names or unknown:
        raise ValueError(
            f"unknown mapping {', '.join(unknown) or repr(selection)}: choose auto, off, or names from {', '.join(scheme())}"
        )
    return names


def _columns(row: dict, fields: list[str]) -> dict:
    return {column: row[column] for column in fields if row.get(column)}


def _apply_mappings(frontmatter: dict, concept_type: str, fields: list[str]) -> None:
    """Replace each selected field with its source row where the scheme lists the type; otherwise drop it. A list names several rows."""
    for field_name in fields:
        mapping = scheme()[field_name]
        frontmatter.pop(field_name, None)
        if concept_type not in mapping["types"]:
            continue
        lookup = _SOURCES[mapping["from"]]
        name = frontmatter.get(mapping["key"])
        if isinstance(name, list):
            rows = [lookup(item) for item in name if isinstance(item, str)]
            blocks = [_columns(row, mapping["fields"]) for row in rows if row is not None]
            if blocks:
                frontmatter[field_name] = blocks
            continue
        row = lookup(name) if isinstance(name, str) else None
        if row is not None:
            frontmatter[field_name] = _columns(row, mapping["fields"])


def render(concept: ConceptFile, *, path: Path | None = None, mappings: str = "auto") -> str:
    """Serialize a ConceptFile into OKF-format markdown (YAML frontmatter + body).

    `path` is the file this rendering will be written to (or is being
    checked against) -- when given, a footnote citing another file in the
    same repo renders its resource as a clickable relative link instead of
    plain text; omit it (the default) to render exactly as before.

    `mappings` picks the generated frontmatter data that data/okf-scheme.yaml
    names: `auto` (the default) applies all of it, `off` applies none (fields
    already in the file stay as they are), and a comma-separated list of
    mapping names applies only those (the others stay as they are)."""
    frontmatter = {
        "type": concept.type,
        "title": concept.title,
        "description": concept.description,
        "tags": concept.tags,
        "level": concept.level,
        "sources": [
            {"id": s.id, "resource": s.resource, "title": s.title, "author": s.author} for s in concept.sources
        ],
        "generated": {
            "by": concept.generated_by,
            "at": datetime.now(timezone.utc).isoformat(),
        },
    }
    frontmatter.update(concept.extra_frontmatter)
    _apply_mappings(frontmatter, concept.type, mapping_fields(mappings))
    frontmatter.setdefault("status", "draft")
    frontmatter.setdefault("verified", concept.verified)

    validate_frontmatter(frontmatter)

    yaml_text = yaml.safe_dump(frontmatter, allow_unicode=True, sort_keys=False)

    # concept.body can already end with a footnote-definitions block from a
    # previous render() -- read() reconstructs a ConceptFile's body as
    # everything after the frontmatter fence, footnotes included (see its
    # own docstring), so a caller that reads an existing file, changes an
    # unrelated field (e.g. pipeline.py's pruning step flipping `status`),
    # and writes it back would otherwise get a second footnote block
    # appended on top of the first. Stripping any such lines before
    # recomputing keeps this idempotent regardless of where `body` came
    # from, and self-heals a file already corrupted by this bug's absence.
    referenced_ids = referenced_footnote_ids(concept.body)
    body = _FOOTNOTE_DEF_LINE_RE.sub("", concept.body).rstrip("\n")

    footnote_lines = [
        f"[^{source.id}]: {source.title}, {source.author} ({_footnote_resource_text(source, path)})"
        for source in concept.sources
        if source.id in referenced_ids
    ]

    text = f"---\n{yaml_text}---\n{body}"
    if footnote_lines:
        text += "\n\n" + "\n".join(footnote_lines) + "\n"
    return text


def _read_existing(path: Path) -> tuple[dict, str] | None:
    """Read and parse `path`'s frontmatter and body in one pass.

    Returns None if `path` doesn't exist, or exists but can't be parsed as
    OKF markdown (e.g. a human edit broke the `---` fence, or an unrelated
    file happens to sit in the same directory) — a bad existing file should
    never crash the caller, since this is exactly the file a human is most
    likely to have hand-edited.
    """
    if not path.exists():
        return None
    try:
        _, yaml_text, body = path.read_text().split("---\n", 2)
        return yaml.safe_load(yaml_text), body
    except (ValueError, yaml.YAMLError):
        return None


def read_frontmatter(path: Path) -> dict | None:
    """Read `path` and parse the YAML between its first two `---` lines into a dict."""
    existing = _read_existing(path)
    return existing[0] if existing is not None else None


def resolve_slug(out_dir: Path, slug: str, lemma: str, disambiguator: str | None = None) -> str:
    """Resolve the on-disk slug to actually use for `lemma`'s concept file in `out_dir`."""

    def _held_by_other_lemma(candidate_slug: str) -> bool:
        existing = read_frontmatter(out_dir / f"{candidate_slug}.md")
        return existing is not None and existing.get("lemma") != lemma

    if not _held_by_other_lemma(slug):
        return slug

    if disambiguator is not None:
        disambiguated = f"{slug}-{disambiguator}"
        if not _held_by_other_lemma(disambiguated):
            return disambiguated

    suffix = 2
    while True:
        candidate = f"{slug}-{suffix}"
        if not _held_by_other_lemma(candidate):
            return candidate
        suffix += 1


def _strip_generated_at(frontmatter: dict) -> dict:
    stripped = dict(frontmatter)
    generated = stripped.get("generated")
    if isinstance(generated, dict):
        stripped["generated"] = {k: v for k, v in generated.items() if k != "at"}
    return stripped


def write(concept: ConceptFile, path: Path, *, mappings: str = "auto") -> bool:
    """Write `concept` to `path`, with the generated data `mappings` picks (see render).

    Verification-preserving: if `path` already exists, its current
    `verified:` frontmatter list is merged into `concept` before rendering,
    so a human-added `verified` entry is never silently discarded by a
    later pipeline run.

    Idempotent on everything else: if the rendered content (including the
    merged `verified` list) is byte-identical to what's already on disk,
    ignoring only `generated.at`, the file is left untouched. Returns True
    if the file was written/changed, False if it was already up to date.
    """
    existing = _read_existing(path)

    if existing is not None:
        existing_frontmatter, existing_body = existing
        extra_frontmatter = dict(concept.extra_frontmatter)
        extra_frontmatter["verified"] = existing_frontmatter.get("verified", [])
        concept = replace(concept, extra_frontmatter=extra_frontmatter)

    rendered = render(concept, path=path, mappings=mappings)

    if existing is not None:
        _, rendered_yaml, rendered_body = rendered.split("---\n", 2)
        rendered_frontmatter = yaml.safe_load(rendered_yaml)
        if (
            _strip_generated_at(existing_frontmatter) == _strip_generated_at(rendered_frontmatter)
            and existing_body == rendered_body
        ):
            return False

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(rendered)
    return True


def read(path: Path) -> ConceptFile | None:
    """Read `path` back into a ConceptFile — e.g. so a caller can change one
    field (pipeline.py's pruning step flips `status` to "deprecated") and
    write it back through write()'s normal verification-preserving path.

    Returns None if `path` doesn't exist, can't be parsed as OKF markdown,
    or is missing a field every concept file requires (mirrors
    _read_existing's leniency — a bad existing file, most likely a human
    hand-edit, should never crash the caller).
    """
    existing = _read_existing(path)
    if existing is None:
        return None
    frontmatter, body = existing
    if not isinstance(frontmatter, dict):
        return None

    try:
        return ConceptFile(
            type=frontmatter["type"],
            title=frontmatter["title"],
            description=frontmatter["description"],
            tags=frontmatter["tags"],
            level=frontmatter["level"],
            sources=[Source(**s) for s in frontmatter["sources"]],
            generated_by=frontmatter["generated"]["by"],
            body=body,
            extra_frontmatter={
                k: v for k, v in frontmatter.items() if k not in _COMMON_FIELDS and k not in ("type", "verified")
            },
            verified=frontmatter.get("verified", []),
        )
    except (KeyError, TypeError):
        return None
