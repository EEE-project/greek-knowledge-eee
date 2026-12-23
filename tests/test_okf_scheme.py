"""The OKF scheme: which metadata goes into which frontmatter field, how a selection chooses mappings, and what render, check and --mappings do with them."""

import sys
from pathlib import Path

import pytest
import yaml

from okfbuild import ancient_authors, check, cli, okf, works
from okfbuild.okf import ConceptFile, Source, render, write


def _culture(author=None, **extra) -> ConceptFile:
    frontmatter = {"related_words": [], "related_lessons": [], "dialect": []}
    if author is not None:
        frontmatter["author"] = author
    frontmatter.update(extra)
    return ConceptFile(
        type="Cultural Context",
        title="test-culture",
        description="A test concept.",
        tags=["test"],
        level=["B1"],
        sources=[Source(id="src-1", resource="https://example.com", title="Example", author="test")],
        generated_by="human",
        body="## A test\n\nA claim.[^src-1]",
        extra_frontmatter=frontmatter,
    )


def _literary_text(**extra) -> ConceptFile:
    return ConceptFile(
        type="Literary Text",
        title="test-text",
        description="A test text.",
        tags=["test"],
        level=["B1"],
        sources=[Source(id="src-1", resource="https://example.com", title="Example", author="test")],
        generated_by="human",
        body="Text of the passage.",
        extra_frontmatter={"author": "Homer", "work": "Odyssey", "passage": "I.1-10", "language": "grc", **extra},
    )


def _frontmatter(text: str) -> dict:
    return yaml.safe_load(text.split("---\n", 2)[1])


def _culture_file(tmp_path: Path, author: str = "Homer") -> Path:
    """A culture note with no author_data block yet: it is written with the block left out."""
    path = tmp_path / "culture" / "test-culture.md"
    write(_culture(author=author), path, mappings="off")
    return path


# The scheme file itself


def test_the_scheme_maps_the_writer_table_to_author_data_in_culture_notes():
    assert okf.scheme()["author_data"] == {
        "from": "ancient-authors",
        "key": "author",
        "types": ["Cultural Context"],
        "fields": ["name", "aliases", "abbreviations", "tlg"],
    }


def test_the_scheme_maps_the_works_table_to_work_data_in_culture_notes():
    assert okf.scheme()["work_data"] == {
        "from": "works",
        "key": "work",
        "types": ["Cultural Context"],
        "fields": ["title", "tlg", "greek_title", "date", "source", "retrieved"],
    }


def test_every_mapping_uses_known_concept_types_sources_and_columns():
    sample_rows = {"ancient-authors": ancient_authors.row("Homer"), "works": works.row("Iliad")}

    for field, mapping in okf.scheme().items():
        assert set(mapping["types"]) <= okf.CONCEPT_TYPES, field
        assert mapping["from"] in okf._SOURCES, field
        assert set(mapping["fields"]) <= set(sample_rows[mapping["from"]]), field


def test_a_selection_is_auto_every_mapping_off_none_or_the_names_it_lists():
    assert okf.mapping_fields("auto") == list(okf.scheme())
    assert okf.mapping_fields("off") == []
    assert okf.mapping_fields("author_data") == ["author_data"]


def test_a_selection_naming_no_mapping_is_rejected():
    with pytest.raises(ValueError, match="nope"):
        okf.mapping_fields("nope")


# The writer table


def test_row_gives_the_writer_with_its_forms_and_tlg_id():
    homer = ancient_authors.row("Homer")

    assert homer["name"] == "Homer"
    assert homer["tlg"] == "0012"
    assert "Homerus" in homer["aliases"]
    assert {"Hom.", "Il.", "Od."} <= set(homer["abbreviations"])


def test_row_finds_a_writer_by_a_name_in_any_case_and_accent():
    euclides = next(writer for writer in ancient_authors.writers() if writer.name == "Euclides")
    greek_form = next(alias for alias in euclides.aliases if not alias.isascii())

    assert ancient_authors.row(greek_form.upper())["name"] == "Euclides"
    assert ancient_authors.row("homerus")["name"] == "Homer"


def test_row_accepts_the_english_name_of_euclides():
    assert ancient_authors.row("Euclid")["name"] == "Euclides"


def test_row_gives_nothing_for_a_modern_author():
    assert ancient_authors.row("Nikos Kazantzakis") is None
    assert ancient_authors.row("") is None


def test_a_writer_that_lsj_alone_names_has_no_tlg_id():
    assert ancient_authors.row("Aristophanes Byzantinus Philosophus")["tlg"] is None


# Render


def test_render_sets_the_block_of_an_ancient_author_in_a_culture_note():
    block = _frontmatter(render(_culture(author="Homer")))["author_data"]

    assert block["name"] == "Homer"
    assert block["tlg"] == "0012"
    assert set(block) == {"name", "aliases", "abbreviations", "tlg"}


def test_render_gives_no_block_to_a_modern_author():
    assert "author_data" not in _frontmatter(render(_culture(author="Nikos Kazantzakis")))


def test_render_sets_the_block_of_a_work_in_a_culture_note():
    block = _frontmatter(render(_culture(work="Frogs")))["work_data"]

    assert block["title"] == "Frogs"
    assert block["tlg"] == "0019.009"
    assert block["date"] == "405 BC"
    assert set(block) == {"title", "tlg", "greek_title", "date", "source", "retrieved"}


def test_render_sets_one_block_for_each_work_a_list_names():
    blocks = _frontmatter(render(_culture(work=["Iliad", "Odyssey"])))["work_data"]

    assert [block["title"] for block in blocks] == ["Iliad", "Odyssey"]


def test_render_gives_no_work_block_to_a_work_the_table_does_not_name():
    assert "work_data" not in _frontmatter(render(_culture(work="Clouds")))


def test_render_gives_a_modern_work_a_work_block_with_no_tlg_id_and_the_retrieval_date():
    block = _frontmatter(render(_culture(work="Zorba the Greek")))["work_data"]
    row = works.row("Zorba the Greek")

    assert block["title"] == "Zorba the Greek"
    assert block["greek_title"] == row["greek_title"]
    assert str(block["retrieved"]) == row["retrieved"]
    assert "tlg" not in block


def test_render_gives_no_work_block_to_a_literary_text():
    assert "work_data" not in _frontmatter(render(_literary_text()))


def test_render_gives_no_block_to_a_type_the_scheme_does_not_list():
    assert "author_data" not in _frontmatter(render(_literary_text()))


def test_render_drops_a_stale_block_from_a_type_the_scheme_does_not_list():
    assert "author_data" not in _frontmatter(render(_literary_text(author_data={"name": "Stale"})))


def test_render_off_keeps_the_block_the_file_has_and_adds_none():
    stale = {"name": "Stale"}

    assert _frontmatter(render(_culture(author="Homer", author_data=stale), mappings="off"))["author_data"] == stale
    assert "author_data" not in _frontmatter(render(_culture(author="Homer"), mappings="off"))


def test_render_auto_replaces_a_stale_block_and_drops_it_for_a_modern_author():
    fresh = _frontmatter(render(_culture(author="Homer", author_data={"name": "Stale"})))
    assert fresh["author_data"]["name"] == "Homer"

    modern = _frontmatter(render(_culture(author="Nikos Kazantzakis", author_data={"name": "Stale"})))
    assert "author_data" not in modern


def test_render_rejects_an_unknown_selection():
    with pytest.raises(ValueError, match="nope"):
        render(_culture(author="Homer"), mappings="nope")


# The scheme decides, not the code


def test_adding_a_type_to_the_scheme_gives_that_type_its_block(monkeypatch):
    scheme = {"author_data": {**okf.scheme()["author_data"], "types": ["Cultural Context", "Literary Text"]}}
    monkeypatch.setattr(okf, "scheme", lambda: scheme)

    assert _frontmatter(render(_literary_text()))["author_data"]["name"] == "Homer"


def test_shortening_the_fields_shortens_the_block(monkeypatch):
    scheme = {"author_data": {**okf.scheme()["author_data"], "fields": ["name"]}}
    monkeypatch.setattr(okf, "scheme", lambda: scheme)

    assert _frontmatter(render(_culture(author="Homer")))["author_data"] == {"name": "Homer"}


def test_naming_one_mapping_leaves_the_other_untouched(monkeypatch):
    base = okf.scheme()["author_data"]
    scheme = {
        "author_data": {**base, "fields": ["name"]},
        "writer_tlg": {**base, "fields": ["tlg"]},
    }
    monkeypatch.setattr(okf, "scheme", lambda: scheme)
    note = _culture(author="Homer", writer_tlg={"tlg": "stale"})

    fm = _frontmatter(render(note, mappings="author_data"))

    assert fm["author_data"] == {"name": "Homer"}
    assert fm["writer_tlg"] == {"tlg": "stale"}


# Check, fix and the CLI


def test_check_file_reports_a_missing_block_until_fixed(tmp_path):
    path = _culture_file(tmp_path)

    assert any("canonical rendering" in issue.message for issue in check.check_file(path))
    assert check.fix_file(path) is True
    assert check.check_file(path) == []
    assert check.fix_file(path) is False


def test_check_file_reports_an_edited_block_until_fixed(tmp_path):
    path = _culture_file(tmp_path)
    check.fix_file(path)
    path.write_text(path.read_text(encoding="utf-8").replace("name: Homer", "name: Edited", 1), encoding="utf-8")

    assert any("canonical rendering" in issue.message for issue in check.check_file(path))
    assert check.fix_file(path) is True
    assert okf.read(path).extra_frontmatter["author_data"]["name"] == "Homer"
    assert check.check_file(path) == []


def test_check_file_with_mappings_off_accepts_a_note_without_the_block(tmp_path):
    path = _culture_file(tmp_path)

    assert check.check_file(path, mappings="off") == []
    assert check.fix_file(path, mappings="off") is False
    assert "author_data" not in okf.read(path).extra_frontmatter


def test_fix_file_leaves_a_literary_text_alone(tmp_path):
    path = tmp_path / "texts" / "odyssey" / "text.md"
    write(_literary_text(), path)

    assert check.fix_file(path) is False
    assert "author_data" not in okf.read(path).extra_frontmatter


def _run_cli(monkeypatch, repo_root: Path, *args: str) -> None:
    monkeypatch.setattr(cli, "_repo_root", lambda: repo_root)
    monkeypatch.setattr(sys, "argv", ["greek-knowledge", *args])
    cli.main()


def test_cli_check_sets_the_block_unless_told_off(monkeypatch, tmp_path):
    path = _culture_file(tmp_path)

    with pytest.raises(SystemExit) as exc_info:
        _run_cli(monkeypatch, tmp_path, "check", str(path))
    assert exc_info.value.code == 1

    _run_cli(monkeypatch, tmp_path, "check", "--mappings", "off", str(path))
    _run_cli(monkeypatch, tmp_path, "check", "--fix", str(path))

    assert okf.read(path).extra_frontmatter["author_data"]["name"] == "Homer"


def test_cli_check_fix_with_mappings_off_adds_no_block(monkeypatch, tmp_path):
    path = _culture_file(tmp_path)

    _run_cli(monkeypatch, tmp_path, "check", "--fix", "--mappings", "off", str(path))

    assert "author_data" not in okf.read(path).extra_frontmatter


def test_cli_check_rejects_an_unknown_mapping_name(monkeypatch, tmp_path):
    with pytest.raises(SystemExit) as exc_info:
        _run_cli(monkeypatch, tmp_path, "check", "--mappings", "nope")

    assert exc_info.value.code == 2


def _scheme_with(monkeypatch, tmp_path, mapping_lines: str) -> None:
    path = tmp_path / "okf-scheme.yaml"
    path.write_text(f"mappings:\n  author_data:\n{mapping_lines}", encoding="utf-8")
    monkeypatch.setattr(okf, "SCHEME", path)
    okf.scheme.cache_clear()


def test_a_mapping_that_names_no_known_source_is_an_error(monkeypatch, tmp_path):
    _scheme_with(monkeypatch, tmp_path, "    from: no-such-source\n    types: []\n")
    try:
        with pytest.raises(ValueError, match="unknown source"):
            okf.scheme()
    finally:
        okf.scheme.cache_clear()


def test_a_mapping_that_names_an_unknown_concept_type_is_an_error(monkeypatch, tmp_path):
    _scheme_with(monkeypatch, tmp_path, "    from: works\n    types: [Not A Type]\n")
    try:
        with pytest.raises(ValueError, match="unknown concept types"):
            okf.scheme()
    finally:
        okf.scheme.cache_clear()
