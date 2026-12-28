"""The README, the indexes and references/ are plain pages that `greek-knowledge check` does not read: test their rows and links."""

import re

import pytest

_LINK = re.compile(r"\]\(([^()\s]+)\)")
_LINK_IN_A_LINK = re.compile(r"\[\[[^\[\]]*\]\([^()]*\)\]\([^()]*\)")   # [[a](b)](b): Markdown shows the outer brackets as text


@pytest.fixture
def pages(repo_root):
    """The text of each page."""
    paths = [repo_root / "README.md", repo_root / "index.md", *repo_root.glob("[a-z]*/**/index.md"), *repo_root.glob("references/sources/*.md")]
    return {path: path.read_text(encoding="utf-8") for path in paths}


def _dead_links(path, text):
    """The links of a page into this repo that lead to no file."""
    targets = [target.partition("#")[0] for target in _LINK.findall(text) if ":" not in target]
    return [target for target in targets if target and not (path.parent / target).exists()]


def test_the_readme_has_exactly_one_row_for_each_source_note(repo_root):
    table = (repo_root / "README.md").read_text(encoding="utf-8").partition("\n## Sources\n")[2].partition("\n## ")[0]
    rows = re.findall(r"^\|.*\]\(references/sources/([^()/]+)\) \|$", table, re.MULTILINE)

    assert sorted(rows) == sorted(note.name for note in (repo_root / "references" / "sources").glob("*.md"))


def test_every_link_leads_to_a_file(pages):
    assert {path: dead for path, text in pages.items() if (dead := _dead_links(path, text))} == {}


def test_no_link_stands_inside_another_link(pages):
    assert {path: found for path, text in pages.items() if (found := _LINK_IN_A_LINK.findall(text))} == {}
