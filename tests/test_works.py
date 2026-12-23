"""The works table: the works it names, and what each row holds (the title, the TLG id where the catalog has one, a Greek title, the date the source gives, and the source)."""

from datetime import date
import unicodedata

import pytest

from okfbuild import works

ANCIENT = {
    "Frogs": "0019.009",
    "Iliad": "0012.001",
    "Odyssey": "0012.002",
    "Elements": "1799.001",
    "Acharnians": "0019.001",
}
MODERN = ["Zorba the Greek", "Ithaka"]


def test_the_table_names_the_ancient_works_with_their_catalog_ids():
    for title, tlg in ANCIENT.items():
        assert works.row(title)["tlg"] == tlg


def test_a_modern_work_has_no_tlg_id():
    for title in MODERN:
        assert works.row(title)["tlg"] is None


def test_a_work_outside_the_table_has_no_row():
    assert works.row("Clouds") is None
    assert works.row("") is None


def test_every_row_has_a_date_and_a_web_source_and_gives_its_title_back():
    for title in [*ANCIENT, *MODERN]:
        found = works.row(title)

        assert found["title"] == title
        assert found["date"]
        assert found["source"].startswith("https://en.wikipedia.org/wiki/")
        date.fromisoformat(found["retrieved"])


def test_each_greek_title_is_nfc_greek_text():
    for title in [*ANCIENT, *MODERN]:
        greek = works.row(title)["greek_title"]

        assert unicodedata.normalize("NFC", greek) == greek
        assert all(unicodedata.name(ch, "").startswith("GREEK") for ch in greek if ch.isalpha())
        assert any(unicodedata.name(ch, "").startswith("GREEK") for ch in greek)


def test_the_date_of_the_frogs_is_the_year_the_source_gives_for_its_performance():
    assert works.row("Frogs")["date"] == "405 BC"


def test_two_rows_with_one_title_are_an_error(monkeypatch, tmp_path):
    header = "author\ttitle\tgreek_title\tdate\tsource\tretrieved\tquote\n"
    row = "A\tSame\tx\t1900\thttps://en.wikipedia.org/wiki/X\t2026-12-23\tq\n"
    path = tmp_path / "works.tsv"
    path.write_text(header + row + row, encoding="utf-8")
    monkeypatch.setattr(works, "TABLE", path)
    works._table.cache_clear()
    try:
        with pytest.raises(ValueError, match="twice"):
            works._table()
    finally:
        works._table.cache_clear()


def test_a_title_the_catalog_does_not_name_once_is_an_error(monkeypatch):
    monkeypatch.setattr(works, "_catalog", lambda: {})

    with pytest.raises(ValueError, match="Frogs"):
        works.row("Frogs")


def test_a_modern_work_is_not_looked_up_in_the_catalog(monkeypatch):
    monkeypatch.setattr(works, "_catalog", lambda: {})

    assert works.row("Zorba the Greek")["tlg"] is None
