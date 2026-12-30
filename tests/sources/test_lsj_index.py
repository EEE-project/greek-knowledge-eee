from pathlib import Path
from unittest.mock import patch

import defusedxml.common
import defusedxml.ElementTree as ET
import pytest

from okfbuild.sources.disk_cache import KeyedJsonCache
from okfbuild.sources.lsj_index import (
    CachedLSJGloss,
    CachedLSJIndex,
    LSJCitation,
    LSJIndex,
    LSJText,
    _CACHE_FORMAT_VERSION,
    _CACHE_MISS,
    _beta_code_to_greek,
    _decode_cached_entry,
    _extract_segments,
    _extract_text,
    _first_gloss,
    _load_entries,
    _load_glosses,
    load_gloss_overrides,
    _needs_boundary_space,
)

FIXTURES_DIR = Path(__file__).parent.parent / "fixtures" / "sources"
LSJ_FIXTURE_DIR = FIXTURES_DIR / "lsj"


def _seeded_index(cache_dir: Path) -> CachedLSJIndex:
    return CachedLSJIndex(cache_dir, tei_xml_dir=LSJ_FIXTURE_DIR)


def _joined_text(segments) -> str:
    return " ".join(s.text for s in segments)


def _assert_agathos_entry(segments) -> None:
    assert segments is not None
    assert "good" in _joined_text(segments)


# --- migrated from the flat-string era (existing 7 tests, adapted) ---


def test_load_returns_entry_text_for_known_headword():
    index = LSJIndex.load(FIXTURES_DIR / "lsj")
    segments = index.lookup("ἀγαθός")
    _assert_agathos_entry(segments)


def test_load_rejects_billion_laughs_entity_expansion():
    with pytest.raises(defusedxml.common.EntitiesForbidden):
        LSJIndex.load(FIXTURES_DIR / "lsj_billion_laughs")


def test_cached_index_resolves_from_dump_on_first_lookup(tmp_path):
    index = _seeded_index(tmp_path / "cache")
    segments = index.lookup("ἀγαθός")
    _assert_agathos_entry(segments)


def test_cached_index_persists_across_instances_without_the_dump(tmp_path):
    cache_dir = tmp_path / "cache"
    _seeded_index(cache_dir).lookup("ἀγαθός")

    # A fresh instance, no tei_xml_dir at all -- the previous lookup's
    # answer must already be on disk, not just held in the first
    # instance's memory.
    reopened = CachedLSJIndex(cache_dir)

    segments = reopened.lookup("ἀγαθός")
    _assert_agathos_entry(segments)


def test_cached_index_caches_confirmed_absence(tmp_path):
    cache_dir = tmp_path / "cache"
    first = _seeded_index(cache_dir)

    assert first.lookup("not-in-fixture") is None
    assert (cache_dir / "not-in-fixture.json").exists()

    # Confirmed-absent headwords must stay resolvable with no dump available.
    reopened = CachedLSJIndex(cache_dir)
    assert reopened.lookup("not-in-fixture") is None


def test_cached_index_miss_without_dump_available_is_not_cached(tmp_path):
    cache_dir = tmp_path / "cache"
    index = CachedLSJIndex(cache_dir)  # no tei_xml_dir -- dump unavailable

    assert index.lookup("ἀγαθός") is None
    assert list(cache_dir.iterdir()) == []


def test_cached_index_rejects_billion_laughs_entity_expansion(tmp_path):
    index = CachedLSJIndex(tmp_path / "cache", tei_xml_dir=FIXTURES_DIR / "lsj_billion_laughs")

    with pytest.raises(defusedxml.common.EntitiesForbidden):
        index.lookup("ἀγαθός")


# --- English gloss: _first_gloss, _load_glosses, CachedLSJGloss ---


def _sense(body: str):
    return ET.fromstring(f'<entryFree><sense level="1">{body}</sense></entryFree>')


@pytest.mark.parametrize(
    ("body", "gloss"),
    [
        ("<tr>Aër.</tr><tr>Pl..</tr><tr>give freely,</tr>", "give freely"),
        ("<tr>good:</tr>", "good"),
        ("<tr>come on!</tr>", "come on"),
        ("<tr>go</tr>", "go"),
        ("<tr>Troy</tr>", "Troy"),
        ("<cit><tr>from a quotation</tr></cit><tr>fear</tr>", "fear"),
        ("<tr>ṛṇóti</tr><tr>a</tr>", None),
        ("<tr>nar-</tr>", None),
        ("<tr>aB*</tr>", None),
    ],
)
def test_first_gloss_is_the_first_english_translation_outside_citations(body, gloss):
    assert _first_gloss(_sense(body)) == gloss


def test_load_glosses_keys_by_greek_headword_and_keeps_the_first_entry_with_a_gloss(tmp_path):
    (tmp_path / "dump.xml").write_text(
        "<TEI><text><body>"
        '<entryFree key="a)gaqo/s"><sense level="1"><tr>Aër.</tr></sense></entryFree>'
        '<entryFree key="a)gaqo/s"><sense level="1"><tr>good:</tr></sense></entryFree>'
        '<entryFree key="a)gaqo/s"><sense level="1"><tr>other</tr></sense></entryFree>'
        '<entryFree key="fe/ro"><sense><cit><tr>quoted only</tr></cit></sense></entryFree>'
        "</body></text></TEI>",
        encoding="utf-8",
    )

    assert _load_glosses(tmp_path) == {_beta_code_to_greek("a)gaqo/s"): "good"}


def test_index_and_gloss_cache_share_one_parse_of_the_dump(tmp_path, monkeypatch):
    dump = tmp_path / "dump"
    dump.mkdir()
    (dump / "dump.xml").write_text(
        "<TEI><text><body>"
        '<entryFree key="fe/ro"><sense level="1"><tr>bear</tr></sense></entryFree>'
        "</body></text></TEI>",
        encoding="utf-8",
    )
    parses = []
    real_parse = ET.parse

    def counting_parse(*args, **kwargs):
        parses.append(args)
        return real_parse(*args, **kwargs)

    monkeypatch.setattr(ET, "parse", counting_parse)
    glosses: dict[str, str] = {}
    index = CachedLSJIndex(cache_dir=tmp_path / "index-cache", tei_xml_dir=dump, glosses=glosses)
    gloss = CachedLSJGloss(cache_dir=tmp_path / "gloss-cache", tei_xml_dir=dump, glosses=glosses)

    assert index.lookup(_beta_code_to_greek("fe/ro")) is not None
    assert gloss.lookup(_beta_code_to_greek("fe/ro")) == "bear"
    assert len(parses) == 1


def test_a_reviewed_override_wins_over_a_cached_gloss(tmp_path):
    KeyedJsonCache(tmp_path / "cache").write("headword", "Old")
    source = CachedLSJGloss(cache_dir=tmp_path / "cache", overrides={"headword": "Reviewed"})

    assert source.lookup("headword") == "Reviewed"


def test_a_blank_override_means_no_gloss_even_when_one_is_cached(tmp_path):
    KeyedJsonCache(tmp_path / "cache").write("headword", "Old")
    source = CachedLSJGloss(cache_dir=tmp_path / "cache", overrides={"headword": None})

    assert source.lookup("headword") is None


def test_load_gloss_overrides_reads_the_lemma_and_gloss_columns(tmp_path):
    path = tmp_path / "overrides.tsv"
    path.write_text("lemma\tgloss\tsource\nheadword\tReviewed\tnote\nother\t\tnote\n", encoding="utf-8")

    assert load_gloss_overrides(path) == {"headword": "Reviewed", "other": None}


def test_load_glosses_skips_an_entry_with_no_headword(tmp_path):
    (tmp_path / "dump.xml").write_text(
        '<TEI><text><body><entryFree><sense level="1"><tr>keyless</tr></sense></entryFree></body></text></TEI>',
        encoding="utf-8",
    )

    assert _load_glosses(tmp_path) == {}


def test_gloss_cache_resolves_from_dump_then_answers_without_it(tmp_path):
    cache_dir = tmp_path / "cache"
    agathos = _beta_code_to_greek("a)gaqo/s")

    assert CachedLSJGloss(cache_dir, tei_xml_dir=LSJ_FIXTURE_DIR).lookup(agathos) == "good"
    assert CachedLSJGloss(cache_dir).lookup(agathos) == "good"


def test_gloss_cache_stores_a_confirmed_absence_as_null(tmp_path, caplog):
    cache_dir = tmp_path / "cache"

    assert CachedLSJGloss(cache_dir, tei_xml_dir=LSJ_FIXTURE_DIR).lookup("not-in-fixture") is None
    assert (cache_dir / "not-in-fixture.json").read_text(encoding="utf-8") == "null"

    # Answered from the cache: no dump, and no cache-miss warning either.
    assert CachedLSJGloss(cache_dir).lookup("not-in-fixture") is None
    assert "LSJ gloss cache miss" not in caplog.text


def test_gloss_cache_miss_without_the_dump_is_not_cached(tmp_path):
    cache_dir = tmp_path / "cache"

    assert CachedLSJGloss(cache_dir).lookup(_beta_code_to_greek("a)gaqo/s")) is None
    assert list(cache_dir.iterdir()) == []


# --- core segmentation invariant ---


def test_two_citations_in_one_run_produce_independent_citations():
    index = LSJIndex.load(FIXTURES_DIR / "lsj")
    segments = index.lookup("ἄατος")

    citations = [s for s in segments if isinstance(s, LSJCitation)]
    # entry f3 alone has 3 citable units (Il., Pi., Pl.); entry f3b (the
    # homograph, merged in) adds 2 more (Od., Id.) -- at least the first
    # 3 must each be independent objects with their own metadata, not one
    # shared segment for the whole run.
    il_citation = next(c for c in citations if c.author_abbreviation == "Il.")
    pi_citation = next(c for c in citations if c.author_abbreviation == "Pi.")
    assert il_citation is not pi_citation
    assert il_citation.dialects == ()
    assert pi_citation.dialects == ("Dor.",)
    assert il_citation.tlg_author == "0012"
    assert pi_citation.tlg_author == "0033"


def test_no_text_segment_contains_citation_content():
    """Checked across the WHOLE fixture's parsed output (every headword,
    every real citation abbreviation actually present), not spot-checked
    against a couple of hardcoded strings on one or two entries -- a
    narrower version of this test wouldn't catch a leak of an
    abbreviation it didn't happen to name."""
    entries = _load_entries(FIXTURES_DIR / "lsj")
    all_citations = [s for segs in entries.values() for s in segs if isinstance(s, LSJCitation)]
    real_abbreviations = {c.author_abbreviation for c in all_citations if c.author_abbreviation}
    assert real_abbreviations, "expected the fixture to contain at least one real abbreviation"

    for segments in entries.values():
        for segment in segments:
            if isinstance(segment, LSJText):
                for abbreviation in real_abbreviations:
                    assert abbreviation not in segment.text, (
                        f"citation abbreviation {abbreviation!r} leaked into plain text {segment.text!r}"
                    )


def test_untagged_citation_still_produces_citation_object():
    index = LSJIndex.load(FIXTURES_DIR / "lsj")
    segments = index.lookup("θιός")
    citations = [s for s in segments if isinstance(s, LSJCitation)]
    # The second bibl in entry f2 (biblScope 5.1, no <author> at all) is
    # still its own untagged citable unit, distinguishable from prose.
    untagged = [c for c in citations if c.author_abbreviation is None]
    assert len(untagged) == 1
    assert "5.1" in untagged[0].text


# --- dialect-tag scoping (per section-01's verified table) ---


def test_dialect_pattern_a_broad_inheritance_across_multiple_citations():
    """Boeot. precedes the sio/s orth variant (Pattern A) with NO <sense>
    boundary before either citation that follows -- both must inherit
    it."""
    index = LSJIndex.load(FIXTURES_DIR / "lsj")
    segments = index.lookup("θιός")
    citations = [s for s in segments if isinstance(s, LSJCitation)]
    assert len(citations) == 2
    assert all(c.dialects == ("Boeot.",) for c in citations)


def test_dialect_pattern_b_applies_only_to_the_immediately_following_citation():
    """Dor. sits directly between two <cit> elements in entry f3 -- only
    the second (Pi.) gets it; the first (Il., before the marker) and the
    third (Pl., a bare <bibl> after a comma with real intervening prose
    "cf.") must not."""
    index = LSJIndex.load(FIXTURES_DIR / "lsj")
    segments = index.lookup("ἄατος")
    citations = [s for s in segments if isinstance(s, LSJCitation)]
    by_abbrev = {c.author_abbreviation: c for c in citations}
    assert by_abbrev["Il."].dialects == ()
    assert by_abbrev["Pi."].dialects == ("Dor.",)
    assert by_abbrev["Pl."].dialects == ()


def test_dialect_pattern_c_parenthetical_after_foreign_quote():
    """The other real, directly-quoted shape from section-01's table
    (row 2/3): a <gramGrp> in parentheses immediately after a
    <foreign>-quoted form, immediately before that form's own <bibl> --
    scoped to just that one citation, matching Pattern B's outcome
    exactly (this project's own real example: e)fi/hmi's "thnei\\ ga\\r
    e)fi/sdei (Dor.) Theoc. 5.97"). No fixture entry exercises this
    shape, so constructed directly."""
    xml = """<entryFree key="test">
        <sense><foreign lang="greek">quoted form</foreign> (<gramGrp><gram type="dialect">Dor.</gram></gramGrp>)
        <bibl n="urn:cts:greekLit:tlg0005.tlg001.perseus-grc1:5:97"><author>Theoc.</author></bibl>.</sense>
    </entryFree>"""
    root = ET.fromstring(xml)
    citations = [s for s in _extract_segments(root) if isinstance(s, LSJCitation)]
    assert len(citations) == 1
    assert citations[0].author_abbreviation == "Theoc."
    assert citations[0].dialects == ("Dor.",)


def test_text_segment_preserves_trailing_space_before_citation():
    """Real, verified bug (found reviewing this branch after an earlier,
    narrower spacing fix and its own verification both missed it):
    flush_text() used to collapse text via " ".join(text.split()), which
    strips ALL leading/trailing whitespace, not just internal runs -- so
    a real trailing space right before a citation (e.g. "Ion. " ahead of
    its <bibl>) was silently deleted, and the citation's rendered text
    fused directly onto the preceding word with no separator at all.
    Checks the extraction-level segment text directly, not
    render_lsj_entry()'s output or the _joined_text() test helper above
    (which inserts its own separators and so cannot catch this class of
    bug) -- this is the level flush_text() actually operates at."""
    xml = """<entryFree key="test">
        <sense>Ion. <bibl n="urn:cts:greekLit:tlg0012.tlg001.perseus-grc2:8:403"><author>Il.</author></bibl></sense>
    </entryFree>"""
    root = ET.fromstring(xml)
    segments = _extract_segments(root)
    text_segments = [s for s in segments if isinstance(s, LSJText)]
    assert text_segments, "expected at least one LSJText segment before the citation"
    assert text_segments[-1].text.endswith(" "), (
        f"text segment before the citation must keep its trailing space, got {text_segments[-1].text!r}"
    )


def test_whitespace_only_span_between_two_citations_still_separates_them():
    """The other side of the same fix: flush_text() must not skip
    flushing a span that collapses to nothing but a single space (e.g.
    exactly one space between two citations, nothing else) -- that space
    is the only thing keeping the two citations apart once rendered, so
    treating an all-whitespace span as "nothing to flush" would silently
    reintroduce fusion for citation-to-citation boundaries specifically."""
    xml = """<entryFree key="test">
        <sense><bibl n="urn:cts:greekLit:tlg0012.tlg001.perseus-grc2:8:403"><author>Il.</author></bibl> <bibl n="urn:cts:greekLit:tlg0016.tlg001.perseus-grc1:4:30"><author>Hdt.</author></bibl></sense>
    </entryFree>"""
    root = ET.fromstring(xml)
    segments = _extract_segments(root)
    citations = [i for i, s in enumerate(segments) if isinstance(s, LSJCitation)]
    assert len(citations) == 2
    between = segments[citations[0] + 1 : citations[1]]
    assert between == [LSJText(" ")], f"expected exactly one space segment between the two citations, got {between!r}"


def test_prose_fallback_dialect_marker_gets_leading_space_when_preceding_text_has_none():
    """Real, verified bug found against the actual real-dump content
    (μιν's own entry: 'in all genders, = νινDor. (q. v.)', fused with no
    separator at all): flush_pending_as_prose() -- case 4, a dialect
    marker with nothing to attach to -- always appended a trailing space
    after the marker's raw_text, but never checked whether the
    ALREADY-accumulated text before it needed a leading one. Unlike the
    citation-boundary bug, this one isn't at a segment boundary at all --
    it fuses two pieces of text captured inside the SAME LSJText segment
    -- so render_lsj_entry()'s own defensive space-insertion (which only
    runs between segments) can never catch it; it has to be fixed at
    the point of accumulation. Checks the segment's own text directly,
    not the _joined_text() helper above (which inserts its own
    separators and so cannot catch this class of bug at all)."""
    xml = """<entryFree key="test">
        <sense>in all genders, = νιν<gramGrp><gram type="dialect">Dor.</gram></gramGrp> (q. v.), both forms.</sense>
    </entryFree>"""
    root = ET.fromstring(xml)
    segments = _extract_segments(root)
    assert len(segments) == 1
    assert isinstance(segments[0], LSJText)
    assert "νιν Dor." in segments[0].text
    assert "νινDor." not in segments[0].text


def test_two_adjacent_plain_text_tokens_with_no_source_whitespace_still_get_separated():
    """Defense in depth at the Phase-2/append_text() level: two
    directly adjacent <foreign> elements (each independently producing
    its own plain-text token via _flatten_for_dialect_scope()'s
    "orth"/"foreign" branch, never going through _extract_text()'s own
    recursion at all) can land back-to-back in the flat token stream
    with nothing between them if the source markup had no explicit
    space either. Investigating ἐρύκω's own real fused entry
    ('ἐρυκέμεν εὐρύοπαΖῆν') originally suggested this exact shape, but
    tracing it to the real raw XML found something different -- a
    single, unsplit text node with the space missing in Perseus's own
    digitization (documented as a known limitation in
    references/sources/lsj.md, not fixable at any element boundary).
    This test still verifies append_text()'s own guard is correct for
    the shape it was written to check, independent of which real entry
    (if any) currently exercises it."""
    xml = """<entryFree key="test">
        <sense><foreign lang="greek">εὐρύοπα</foreign><lb/><foreign lang="greek">Ζῆν</foreign> to restrain him.</sense>
    </entryFree>"""
    root = ET.fromstring(xml)
    segments = _extract_segments(root)
    assert len(segments) == 1
    assert isinstance(segments[0], LSJText)
    assert "εὐρύοπα Ζῆν" in segments[0].text
    assert "εὐρύοπαΖῆν" not in segments[0].text


def test_needs_boundary_space_word_to_word_needs_a_space():
    """The two real, verified fusion cases this function exists to fix:
    'νιν' + 'Dor.' and 'εὐρύοπα' + 'Ζῆν' -- both word-to-word boundaries."""
    assert _needs_boundary_space("= νιν", "Dor.")
    assert _needs_boundary_space("ἐρυκέμεν εὐρύοπα", "Ζῆν")


def test_needs_boundary_space_period_ending_abbreviation_needs_a_space():
    """A real word (not punctuation) directly after an abbreviation's
    period still needs a space -- 'Ion.' + 'text' -> 'Ion. text', not
    'Ion.text'."""
    assert _needs_boundary_space("Ion.", "text")


def test_needs_boundary_space_never_inserted_before_attached_punctuation():
    """Real regression, caught by diffing a regenerated file against
    main's own already-correct, pre-this-branch text: a first attempt
    at this rule used plain non-whitespace on both sides, which inserted
    an unwanted space before a comma directly attached to a preceding
    word -- 'c. inf.' + ',...' must stay 'c. inf.,...', not
    'c. inf. ,...'. Attached closing punctuation in general must never
    gain a leading space, regardless of what precedes it."""
    assert not _needs_boundary_space("c. inf.", ", it is good")
    assert not _needs_boundary_space("word", ", more")
    assert not _needs_boundary_space("word", ")")
    assert not _needs_boundary_space("word", ".")


def test_needs_boundary_space_not_inserted_after_opening_punctuation():
    """'(' + 'word' must stay '(word', not '( word'."""
    assert not _needs_boundary_space("(", "word")
    assert not _needs_boundary_space("prefix (", "word")


def test_needs_boundary_space_not_inserted_when_either_side_already_has_space():
    assert not _needs_boundary_space("word ", "next")
    assert not _needs_boundary_space("word", " next")
    assert not _needs_boundary_space("", "word")
    assert not _needs_boundary_space("word", "")


def test_extract_text_inserts_space_between_parent_text_and_nested_child_word():
    """The word-fusion-preventing direction of _extract_text()'s own
    guard, not just the punctuation-preserving one below: a parent
    element's own trailing text directly followed by a nested child
    whose text starts with a real word character, with no explicit
    space anywhere in the source markup -- must get a defensive space,
    the same real mechanism that fused ἐρύκω's real entry (though that
    specific real entry turned out to be one unsplit text node rather
    than a nested-element boundary -- see the docstring above)."""
    xml = """<foreign>parenttext<hi>childword</hi></foreign>"""
    root = ET.fromstring(xml)
    assert _extract_text(root) == "parenttext childword"


def test_extract_text_preserves_attached_punctuation_across_nested_elements():
    """The exact real shape that regressed once already (see
    _needs_boundary_space()'s own docstring): a period-ending
    abbreviation directly followed by attached punctuation, split across
    a parent's text and a nested child/tail -- must stay attached, not
    gain a space."""
    xml = """<tr>c. inf.<hi>,</hi> it is good</tr>"""
    root = ET.fromstring(xml)
    assert _extract_text(root) == "c. inf., it is good"


def test_dialect_transparent_grammar_markup_does_not_break_pattern_b():
    """Real, directly-quoted example from section-01's table (row 2/3):
    a dialect marker separated from its target <cit> only by <per>/
    <number> -- must still attach, not fall through to prose (a
    regression test for a real bug this section's own code review
    caught: <per>3</per>/<number>pl.</number>'s own text contains word
    characters, which a naive "real prose breaks adjacency" check
    mistook for real intervening prose)."""
    xml = """<entryFree key="test">
        <sense><cit><quote lang="greek">e)fi/hti</quote>
        <bibl n="urn:cts:greekLit:tlg0033.tlg004.perseus-grc1:2:9"><author>Pi.</author></bibl></cit>,
        <gramGrp><gram type="dialect">Ion.</gram></gramGrp> <per>3</per><number>pl.</number>
        <cit><quote lang="greek">e)piei=si</quote>
        <bibl n="urn:cts:greekLit:tlg0016.tlg001.perseus-grc1:4:30"><author>Hdt.</author></bibl></cit>.</sense>
    </entryFree>"""
    root = ET.fromstring(xml)
    citations = [s for s in _extract_segments(root) if isinstance(s, LSJCitation)]
    by_abbrev = {c.author_abbreviation: c for c in citations}
    assert by_abbrev["Pi."].dialects == ()
    assert by_abbrev["Hdt."].dialects == ("Ion.",)


def test_dialect_transparent_extended_tags_and_non_dialect_gramgrp():
    """The transparent-tag set found by scanning the whole real dump for
    what actually appears between a dialect marker and its citation
    (beyond section-01's original per/number/tns): itype/mood/gen/pos/
    abbr/pron/subc/pb, plus a non-dialect <gramGrp> (e.g. a real example:
    <gramGrp><gram type="voice">Pass.</gram></gramGrp>) -- structurally
    different from the bare tags (it's a gramGrp, just not a dialect
    one) but the same short-label kind of content, so it needs its own
    dispatch branch, not just a name in _TRANSPARENT_GRAMMAR_TAGS."""
    xml = """<entryFree key="test">
        <sense><cit><quote lang="greek">a)ge/rqh</quote>
        <bibl n="urn:cts:greekLit:tlg0001.tlg001:1"><author>X.</author></bibl></cit>,
        <gramGrp><gram type="dialect">Dor.</gram></gramGrp>
        <itype lang="greek">h=os</itype> <mood>part.</mood> <gen lang="greek">o(</gen>
        <pos>Adj.</pos> <abbr>v.</abbr> <pron>u_</pron> <subc>Dep.</subc>
        <gramGrp><gram type="voice">Pass.</gram></gramGrp>
        <cit><quote lang="greek">a)ge/rqen</quote>
        <bibl n="urn:cts:greekLit:tlg0016.tlg001.perseus-grc1:1:1"><author>Hdt.</author></bibl></cit>.</sense>
    </entryFree>"""
    root = ET.fromstring(xml)
    citations = [s for s in _extract_segments(root) if isinstance(s, LSJCitation)]
    by_abbrev = {c.author_abbreviation: c for c in citations}
    assert by_abbrev["X."].dialects == ()
    assert by_abbrev["Hdt."].dialects == ("Dor.",), (
        "the whole chain of transparent markup between Dor. and the Hdt. citation "
        "must not have broken adjacency"
    )


def test_dialect_untagged_mention_out_of_structural_scope():
    """Row 5 of section-01's table: a dialect abbreviation with no <gram
    type="dialect"> wrapper at all (real example: θεός's bare
    <bibl><author>Cypr.</author></bibl>) is never specially recognized --
    it's just an ordinary citation whose own text happens to look like a
    dialect name, with an empty dialects tuple like any other untagged
    citation."""
    xml = """<entryFree key="test">
        <sense><tr>form</tr>, <bibl><author>Cypr.</author></bibl>.</sense>
    </entryFree>"""
    root = ET.fromstring(xml)
    citations = [s for s in _extract_segments(root) if isinstance(s, LSJCitation)]
    assert len(citations) == 1
    assert citations[0].author_abbreviation == "Cypr."
    assert citations[0].dialects == ()


def test_empty_dialect_gram_is_filtered_not_treated_as_a_real_dialect():
    """Real code gap found by review, confirmed dormant against the real
    dump today (zero empty dialect grams currently exist), fixed
    defensively anyway: an empty/whitespace-only <gram type="dialect">
    used to produce dialects=("",) -- a non-empty, truthy tuple -- which
    would propagate into a malformed rendered tag like "**[]**". A
    <gramGrp> whose only <gram type="dialect"> is empty must be treated
    the same as one with no dialect gram at all (falls through to the
    non-dialect-gramGrp branch, its own text still rendering normally,
    just not as a dialect marker)."""
    xml = """<entryFree key="test">
        <sense><gramGrp><gram type="dialect"></gram></gramGrp>
        <orth lang="greek">no/stos</orth>,
        <bibl><author>Hom.</author></bibl>.</sense>
    </entryFree>"""
    root = ET.fromstring(xml)
    citations = [s for s in _extract_segments(root) if isinstance(s, LSJCitation)]
    assert len(citations) == 1
    assert citations[0].dialects == ()


def test_mixed_empty_and_real_dialect_grams_only_keeps_the_real_one():
    xml = """<entryFree key="test">
        <sense><gramGrp><gram type="dialect"></gram><gram type="dialect">Dor.</gram></gramGrp>
        <orth lang="greek">no/stos</orth>,
        <bibl><author>Hom.</author></bibl>.</sense>
    </entryFree>"""
    root = ET.fromstring(xml)
    citations = [s for s in _extract_segments(root) if isinstance(s, LSJCitation)]
    assert len(citations) == 1
    assert citations[0].dialects == ("Dor.",)


def test_dialect_sense_boundary_resets_active_dialect():
    """A dialect set via Pattern A must not bleed across a <sense>
    boundary into unrelated citations -- constructed directly against
    _extract_segments() rather than the fixture file, to isolate this
    one rule without depending on the fixture's own entry shapes."""
    xml = """<entryFree key="test">
        <orth lang="greek">form</orth>, <gramGrp><gram type="dialect">Dor.</gram></gramGrp>
        <orth lang="greek">variant</orth>, <sense><tr>meaning</tr>,
        <bibl n="urn:cts:greekLit:tlg0001.tlg001:1"><author>X.</author></bibl>.</sense>
    </entryFree>"""
    root = ET.fromstring(xml)
    segments = _extract_segments(root)
    citations = [s for s in segments if isinstance(s, LSJCitation)]
    assert len(citations) == 1
    assert citations[0].dialects == (), "dialect must not survive a <sense> boundary"


def test_dialect_consecutive_adjacent_markers_merge_for_one_target():
    """Two consecutive dialect markers with nothing but whitespace
    between them (and between the second and its target) merge into one
    combined dialects tuple, per the plan's own tuple design -- a
    real, confirmed dump-wide pattern (4 occurrences), though section-01
    found the one directly-verified instance was case 4 (prose
    commentary), not a genuine multi-dialect citation. No real fixture
    entry exercises the genuine-citation case, so this constructs one
    directly to verify the merge mechanism itself works, independent of
    whether real data happens to hit it."""
    xml = """<entryFree key="test">
        <orth lang="greek">form</orth>, <gramGrp><gram type="dialect">Aeol.</gram></gramGrp>
        <gramGrp><gram type="dialect">Dor.</gram></gramGrp>
        <cit TEIform="cit"><quote lang="greek">quo</quote>
        <bibl n="urn:cts:greekLit:tlg0001.tlg001:1"><author>X.</author></bibl></cit>.
    </entryFree>"""
    root = ET.fromstring(xml)
    citations = [s for s in _extract_segments(root) if isinstance(s, LSJCitation)]
    assert len(citations) == 1
    assert citations[0].dialects == ("Aeol.", "Dor.")


def test_dialect_prose_commentary_not_attached_to_any_citation():
    """Aeol. in entry f4 (ἄγαν) is followed by real prose ("and Trag.,
    not in") before the next <bibl> -- free-standing commentary, not
    Pattern A/B. The Hom. citation right after it must be untagged, and
    "Aeol." must still appear as plain rendered text."""
    index = LSJIndex.load(FIXTURES_DIR / "lsj")
    segments = index.lookup("ἄγαν")
    citations = [s for s in segments if isinstance(s, LSJCitation)]
    assert len(citations) == 1
    assert citations[0].dialects == ()
    assert citations[0].author_abbreviation == "Hom."
    assert "Aeol." in _joined_text(segments)


# --- _load_entries() merge/collision fix (a real, verified homograph
# collision -- see _load_entries()'s own docstring for why this uses
# ἄατος rather than the plan's original λέγω example, which turned out
# not to actually collide when checked directly) ---


def test_homograph_entries_merge_not_overwrite():
    entries = _load_entries(FIXTURES_DIR / "lsj")
    segments = entries["ἄατος"]
    citations = [s for s in segments if isinstance(s, LSJCitation)]
    abbreviations = {c.author_abbreviation for c in citations}
    # f3's citations (Il., Pi., Pl.) AND f3b's citations (Od., Id.) must
    # both be present -- last-one-wins would drop f3's entirely.
    assert {"Il.", "Pi.", "Pl."} <= abbreviations
    assert {"Od.", "Id."} <= abbreviations


def test_homograph_merge_inserts_boundary_separator():
    entries = _load_entries(FIXTURES_DIR / "lsj")
    segments = entries["ἄατος"]
    # f3 ends with the bare "Pl." citation's own text ("Ap."-ish, no
    # trailing space); f3b immediately starts with "unwearied,
    # insatiable in battle," -- concatenated with no separator this
    # would read "...Ap.unwearied" run together. Assert the merge
    # boundary (an LSJText("\n\n")) is genuinely present between them,
    # and that no word-run-together artifact appears in the fully
    # joined text.
    assert any(isinstance(s, LSJText) and s.text == "\n\n" for s in segments)
    joined = _joined_text(segments)
    assert "Ap.unwearied" not in joined.replace(" ", "").replace("\n", "")


def test_homograph_fix_does_not_affect_non_colliding_headwords():
    entries = _load_entries(FIXTURES_DIR / "lsj")
    assert "ἀγαθός" in entries
    assert not any(isinstance(s, LSJText) and s.text == "\n\n" for s in entries["ἀγαθός"])


# --- single-pass scanning ---


def test_load_entries_single_pass_when_collector_given():
    """_load_entries() and the TLG-abbreviation-map collection touch each
    source XML file's content exactly once -- verified via a call-count
    spy on ET.parse(), which is the one genuinely expensive step (XML
    parsing); the tlg_abbreviation_collector's own second `.iter()` over
    the already-parsed tree costs nothing extra there."""
    import okfbuild.sources.lsj_index as lsj_index_module

    with patch.object(lsj_index_module.ET, "parse", wraps=lsj_index_module.ET.parse) as spy:
        collector: "dict[str, set[str]]" = {}
        _load_entries(FIXTURES_DIR / "lsj", tlg_abbreviation_collector=collector)

    xml_file_count = len(list((FIXTURES_DIR / "lsj").glob("*.xml")))
    assert spy.call_count == xml_file_count
    # and the collector was genuinely populated, not left empty
    assert collector.get("0012") == {"Il.", "Od."}
    assert collector.get("0059") == {"Pl.", "Id."}


def test_load_entries_collector_matches_independent_lsj_periods_build():
    """The collector-populated map must be identical to what
    lsj_periods.build_tlg_author_abbreviation_map() would independently
    compute over the same directory -- proves the shared single-pass
    path and the standalone path agree, not just that each looks
    internally consistent."""
    from okfbuild.sources.lsj_periods import build_tlg_author_abbreviation_map

    collector: "dict[str, set[str]]" = {}
    _load_entries(FIXTURES_DIR / "lsj", tlg_abbreviation_collector=collector)
    independent = build_tlg_author_abbreviation_map(FIXTURES_DIR / "lsj")
    assert collector == independent


def test_cached_index_with_preloaded_index_never_scans(tmp_path):
    """A caller that already scanned tei_xml_dir for another purpose
    (e.g. sharing one pass with LSJPeriodMap.build() via the same
    collector this file's other single-pass tests exercise) can hand
    CachedLSJIndex the result directly -- lookup() must use it without
    ever calling _load_entries() again, even for a headword that would
    otherwise be a genuine cache miss."""
    preloaded = _load_entries(FIXTURES_DIR / "lsj")
    assert "ἀγαθός" in preloaded  # sanity: the fixture really has this headword

    index = CachedLSJIndex(cache_dir=tmp_path / "cache", preloaded_index=preloaded)
    with patch("okfbuild.sources.lsj_index._load_entries") as spy:
        _assert_agathos_entry(index.lookup("ἀγαθός"))
        assert index.lookup("headword-not-in-any-fixture") is None
    spy.assert_not_called()


# --- LSJIndex/CachedLSJIndex.lookup() ---


def test_cold_lookup_returns_segment_list(tmp_path):
    index = _seeded_index(tmp_path / "cache")
    segments = index.lookup("ἀγαθός")
    assert isinstance(segments, list)
    assert all(isinstance(s, (LSJText, LSJCitation)) for s in segments)


def test_cache_file_on_disk_has_the_new_versioned_format(tmp_path):
    import json
    import urllib.parse

    cache_dir = tmp_path / "cache"
    _seeded_index(cache_dir).lookup("ἀγαθός")

    cache_file = cache_dir / f"{urllib.parse.quote('ἀγαθός', safe='')}.json"
    raw = json.loads(cache_file.read_text(encoding="utf-8"))
    assert raw["format_version"] == 2
    assert raw["segments"][0]["kind"] in ("text", "citation")


def test_warm_lookup_matches_cold_lookup_type_and_shape(tmp_path):
    cache_dir = tmp_path / "cache"
    cold = _seeded_index(cache_dir).lookup("ἄατος")

    reopened = CachedLSJIndex(cache_dir)  # no tei_xml_dir -- forces the cache path
    warm = reopened.lookup("ἄατος")

    assert type(cold) is type(warm)
    assert cold == warm  # structural equality on the dataclasses, not just "both non-empty"


def test_cache_round_trip_preserves_dialects_and_tlg_ids(tmp_path):
    cache_dir = tmp_path / "cache"
    _seeded_index(cache_dir).lookup("θιός")

    reopened = CachedLSJIndex(cache_dir)
    segments = reopened.lookup("θιός")
    citation = next(s for s in segments if isinstance(s, LSJCitation) and s.author_abbreviation == "Hdt.")
    assert citation.dialects == ("Boeot.",)
    assert citation.tlg_author == "0016"
    assert citation.tlg_work == "001"


def test_old_format_cache_entry_treated_as_miss_not_crash(tmp_path):
    """A leftover bare-string cache file from before this section (the
    format every real data/lsj-cache/ file was in) must not crash --
    treated exactly like a fresh miss, re-resolved and rewritten in the
    current format. Written at the exact path KeyedJsonCache itself
    would use for "ἀγαθός", so the lookup below genuinely hits it."""
    import urllib.parse

    cache_dir = tmp_path / "cache"
    cache_dir.mkdir()
    stale_path = cache_dir / f"{urllib.parse.quote('ἀγαθός', safe='')}.json"
    stale_path.write_text('"an old flat-string cache entry, not a dict"', encoding="utf-8")

    index = _seeded_index(cache_dir)
    _assert_agathos_entry(index.lookup("ἀγαθός"))

    # and the stale file was genuinely overwritten in the new format,
    # not left as-is alongside a duplicate:
    reopened = CachedLSJIndex(cache_dir)  # no tei_xml_dir -- forces the cache path
    _assert_agathos_entry(reopened.lookup("ἀγαθός"))


def test_decode_cached_entry_treats_malformed_same_version_dict_as_miss_not_a_crash():
    """Real bug found by review: the old-format test above only exercises
    a pre-this-section bare-string entry -- a SAME-format-version dict
    missing an expected field (e.g. a hand-edited or partially-written
    cache file) raised an uncaught KeyError instead of the _CACHE_MISS
    this function's own docstring promises for "anything that isn't a
    None-or-current-format-version value". The format_version stamp
    exists specifically to make this kind of drift safe; it must cover
    this shape too, not just an outright format mismatch."""
    assert _decode_cached_entry({"format_version": _CACHE_FORMAT_VERSION}) is _CACHE_MISS
    assert _decode_cached_entry({"format_version": _CACHE_FORMAT_VERSION, "segments": "not-a-list"}) is _CACHE_MISS
    assert (
        _decode_cached_entry({"format_version": _CACHE_FORMAT_VERSION, "segments": [{"kind": "text"}]})
        is _CACHE_MISS
    )
    assert (
        _decode_cached_entry(
            {"format_version": _CACHE_FORMAT_VERSION, "segments": [{"kind": "citation", "text": "foo"}]}
        )
        is _CACHE_MISS
    )


def _variant_dialects(after_marker: str) -> "list[tuple[str, tuple[str, ...]]]":
    """(citation text, dialects) for an entry with `after_marker` after a Boeot. mark."""
    xml = f"""<entryFree key="test"><orth lang="greek">form</orth>;
        <gramGrp><gram type="dialect">Boeot.</gram></gramGrp> {after_marker}</entryFree>"""
    return [(s.text, s.dialects) for s in _extract_segments(ET.fromstring(xml)) if isinstance(s, LSJCitation)]


_IG = "<bibl><title>IG</title> 7.3169</bibl>"
_HOM = "<bibl><author>Hom.</author></bibl>"


@pytest.mark.parametrize(
    "between",
    [
        " (Orchom.):-- <tr>water</tr>, of any kind, but in ",  # the definition (the real ὕδωρ)
        "; nom. ",
        ", etc., ",
        ', <foreign lang="greek">allos</foreign> ',  # another form
        ", also in ",
        ", <gramGrp><gram type=\"dialect\">Dor.</gram></gramGrp> forms in ",  # another dialect, as prose
    ],
)
def test_dialect_of_a_variant_ends_where_the_text_leaves_the_variant(between):
    found = _variant_dialects(f'<orth lang="greek">variant</orth> prob. in {_IG}{between}{_HOM}')
    assert found == [("IG 7.3169", ("Boeot.",)), ("Hom.", ())]


@pytest.mark.parametrize("between", [", ", ", al., ", " (Orchom., iii B.C.), cf. ", " (Thebes; dub.), "])
def test_dialect_of_a_variant_covers_a_list_of_citations(between):
    found = _variant_dialects(f'<orth lang="greek">variant</orth> {_IG}{between}{_HOM}')
    assert found == [("IG 7.3169", ("Boeot.",)), ("Hom.", ("Boeot.",))]


def test_dialect_of_a_variant_without_a_citation_does_not_reach_the_definition():
    assert _variant_dialects(f'<orth lang="greek">variant</orth>:-- <tr>goat</tr>, {_HOM}') == [("Hom.", ())]


def test_dialect_of_a_variant_ends_at_a_mark_for_one_citation():
    found = _variant_dialects(
        f'<orth lang="greek">variant</orth> {_IG}, <gramGrp><gram type="dialect">Dor.</gram></gramGrp> {_IG}, {_HOM}'
    )
    assert [dialects for _, dialects in found] == [("Boeot.",), ("Dor.",), ()]


def _mark(dialect: str) -> str:
    return f'<gramGrp><gram type="dialect">{dialect}</gram></gramGrp>'


_ILIAD = '<bibl n="urn:cts:greekLit:tlg0012.tlg001:1:1"><author>Il.</author> 1.1</bibl>'


def _flat(xml_body: str) -> str:
    """The entry as one line, each citation's dialects in [ ] before it."""
    segments = _extract_segments(ET.fromstring(f'<entryFree key="test">{xml_body}</entryFree>'))
    return "".join(
        s.text if isinstance(s, LSJText) else (f"[{'/'.join(s.dialects)}] " if s.dialects else "") + s.text
        for s in segments
    )


@pytest.mark.parametrize(
    ("body", "expected"),
    [
        # οὐκέτι: the mark ends a list in prose, the form after the semicolon is new
        (f'freq. in Hdt., and {_mark("Att.")}; <foreign lang="greek">x</foreign> {_ILIAD}', "freq. in Hdt., and Att.; "),
        # οὐρανός: one citation is Doric, another Boeotian
        (f'{_mark("Dor.")} and {_mark("Boeot.")} <orth lang="greek">x</orth> {_IG}', "Dor. and Boeot. "),
        (f'{_mark("Dor.")}, {_mark("Boeot.")} <orth lang="greek">x</orth> {_IG}', "Dor., Boeot. "),
        # νύμφη: the variant stands inside a parenthesis
        (f'(but {_mark("Dor.")} <orth lang="greek">x</orth>), young wife, {_HOM}', "(but Dor. "),
        # εἰς: nothing but the author shows that the line has the main form
        (f'{_mark("Att.")} <foreign lang="greek">x</foreign>, {_ILIAD}', "Att. "),
    ],
)
def test_a_dialect_that_marks_no_citation_stays_in_the_text(body, expected):
    flat = _flat(body)
    assert flat.startswith(expected)
    assert "[" not in flat


def test_a_dialect_that_marks_a_citation_is_not_repeated_in_the_text():
    flat = _flat(f'{_mark("Boeot.")} <orth lang="greek">x</orth> prob. in {_IG}')
    assert flat.count("Boeot.") == 1
    assert "[Boeot.] IG" in flat


def test_a_mark_after_a_finished_list_belongs_to_the_next_form():
    """ὁράω: "Il. 24.704, and Att., Ep. 2 sg. ὄψεαι Il. 8.471"."""
    flat = _flat(f'{_HOM}, and {_mark("Att.")}, {_mark("Ep.")} <foreign lang="greek">x</foreign> {_ILIAD}')
    assert "and Att., " in flat
    assert "[Ep.] Il. 1.1" in flat


def test_homer_keeps_an_aeolic_form():
    """ἐγώ: LSJ gives ἄμμες in Od. 9.303 as Aeolic."""
    assert "[Aeol.] Il. 1.1" in _flat(f'{_mark("Aeol.")} <foreign lang="greek">x</foreign> {_ILIAD}')
