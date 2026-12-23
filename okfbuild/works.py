"""The works table: each work's title, Greek title, date and source, with its TLG id where the catalog has one."""

import csv
import functools
from pathlib import Path

from okfbuild import ancient_authors

REPO = Path(__file__).resolve().parent.parent
TABLE = REPO / "data" / "works.tsv"
CATALOG = REPO / "data" / "diorisis" / "catalog.tsv"


@functools.cache
def _table() -> dict[str, dict[str, str]]:
    """The table's rows by title. Two rows with one title would be ambiguous, so that is an error."""
    rows: dict[str, dict[str, str]] = {}
    with TABLE.open(encoding="utf-8", newline="") as handle:
        for record in csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE):
            if record["title"] in rows:
                raise ValueError(f"the works table names {record['title']!r} twice")
            rows[record["title"]] = record
    return rows


@functools.cache
def _catalog() -> dict[tuple[str, str], list[str]]:
    """The TLG id, 'tlgAuthor.tlgId', of every (author, title) pair the catalog lists."""
    ids: dict[tuple[str, str], list[str]] = {}
    with CATALOG.open(encoding="utf-8", newline="") as handle:
        for record in csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE):
            key = (record["author"], record["title"])
            ids.setdefault(key, []).append(f"{record['tlgAuthor']}.{record['tlgId']}")
    return ids


def row(title: str) -> dict | None:
    """The row of the work `title` names, or None when the table does not name it."""
    curated = _table().get(title)
    if curated is None:
        return None
    tlg = None
    if ancient_authors.row(curated["author"]) is not None:  # the catalog lists ancient writers only
        ids = _catalog().get((curated["author"], title), [])
        if len(ids) != 1:
            raise ValueError(f"{curated['author']}, {title}: the catalog has {len(ids)} rows for it, not one")
        tlg = ids[0]
    return {
        "title": title,
        "tlg": tlg,
        "greek_title": curated["greek_title"],
        "date": curated["date"],
        "source": curated["source"],
        "retrieved": curated["retrieved"],
    }
