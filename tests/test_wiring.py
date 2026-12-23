"""Tests for okfbuild.wiring.default_source_bundle() and full_source_bundle()."""

from pathlib import Path

import pytest

from okfbuild.sources.lsj_periods import LSJPeriodMap
from okfbuild.wiring import default_source_bundle, full_source_bundle, lsj_dump_missing

LSJ_FIXTURE_DIR = Path(__file__).parent / "fixtures" / "sources" / "lsj"


@pytest.mark.parametrize("present, missing", [([1], 26), (range(1, 28), 0)])
def test_lsj_dump_missing_counts_the_absent_files(tmp_path, present, missing):
    for number in present:
        (tmp_path / f"grc.lsj.perseus-eng{number}.xml").touch()

    assert lsj_dump_missing(tmp_path) == missing


@pytest.mark.parametrize("lsj_tei_xml_dir, found", [(None, False), (LSJ_FIXTURE_DIR, True)])
def test_default_source_bundle_reads_the_lsj_dump_only_when_given(tmp_path, lsj_tei_xml_dir, found):
    (tmp_path / "data" / "iecor").mkdir(parents=True)
    (tmp_path / "data" / "iecor" / "ancient_greek_cognates.tsv").touch()
    (tmp_path / "data" / "lsj-gloss-overrides.tsv").write_text("lemma\tgloss\tsource\n", encoding="utf-8")

    sources = default_source_bundle(tmp_path, lsj_tei_xml_dir=lsj_tei_xml_dir)

    assert (sources.lsj.lookup("ἀγαθός") is not None) is found
    assert len(list((tmp_path / "data" / "lsj-cache").iterdir())) == int(found)


def test_default_source_bundle_wires_every_field(repo_root):
    sources = default_source_bundle(repo_root)

    assert sources.eee_engine is not None
    assert sources.morpheus is not None
    assert sources.lsj is not None
    assert sources.lsj._glosses is sources.lsj_gloss._glosses  # one dump scan fills both LSJ caches
    assert sources.wiktextract is not None
    assert sources.wikipedia is not None
    assert isinstance(sources.byzantine_forms, dict)
    assert sources.iecor is not None
    assert len(sources.iecor) == 170


def test_default_source_bundle_iecor_has_real_entries(repo_root):
    sources = default_source_bundle(repo_root)

    entries = sources.iecor["ὕδωρ"]
    assert entries[0].root_language == "Proto-Indo-European"


def test_default_source_bundle_has_no_lsj_period_map(repo_root):
    """The lighter wiring lookup/build use -- full_source_bundle() below
    is the one that adds it."""
    sources = default_source_bundle(repo_root)

    assert sources.lsj_period_map is None


def test_full_source_bundle_matches_default_source_bundle_except_period_map(repo_root):
    default = default_source_bundle(repo_root)
    full = full_source_bundle(repo_root)

    assert full.eee_engine is default.eee_engine
    assert full.wikipedia is default.wikipedia
    assert full.iecor == default.iecor
    # Environment-dependent (needs the real LSJ dump + Diorisis catalog) --
    # gracefully None without them, a real LSJPeriodMap with them, matching
    # how lsj/wiktextract already degrade without their own real dumps.
    assert full.lsj_period_map is None or isinstance(full.lsj_period_map, LSJPeriodMap)
