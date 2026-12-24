"""The LSJ citation table: which writer an abbreviation stands for, and which writers a note body cites by passage."""

import pytest

from okfbuild import ancient_authors
from scripts import build_ancient_authors as generator
from scripts.build_ancient_authors import (
    ambiguous_brackets,
    front_matter_by_tlg,
    lsj_rows,
    owners,
    unsupported_brackets,
)


def test_homer_is_named_by_his_abbreviations_and_by_his_works():
    homer = ancient_authors.owner_of("Hom.")

    assert homer is not None and homer.name == "Homer"
    assert ancient_authors.owner_of("Il.") == homer
    assert ancient_authors.owner_of("Od.") == homer


def test_euclides_is_named_by_the_abbreviation_lsj_cites():
    assert ancient_authors.owner_of("Euc.").name == "Euclides"


def test_cited_writers_reads_passage_citations_only():
    body = "**[3rd c. BC]** Euc. 10.17; Hom. Il. 2.5; Od. 1.1; Eucl 5; Homeric 2"

    assert ancient_authors.cited_writers(body) == frozenset({"Euclides", "Homer"})


def test_footnote_definitions_are_not_citations():
    body = "Claim.[^s]\n\n[^s]: t, Sophocles (1887), curated: S. OT 213"

    assert ancient_authors.cited_writers(body) == frozenset()


def test_a_shared_abbreviation_goes_to_a_named_writer_not_an_unnamed_lower_id():
    assert owners({"0061": ["Luc."], "0062": ["Luc."]}, {"0062"})["Luc."] == "0062"
    assert owners({"0010": ["Ab."], "0020": ["Ab."]}, {"0010", "0020"})["Ab."] == "0010"


def test_id_is_not_an_abbreviation_of_any_writer():
    assert owners({"0001": ["Id.", "A.R."], "0002": ["Id."]}, {"0001", "0002"}) == {"A.R.": "0001"}


def test_the_legend_names_the_whole_writer_not_only_the_first_word():
    full_names = {"Diosc.Hist.": ["Dioscorides Medicus", "Dioscorides Historicus"]}

    assert lsj_rows(full_names, {"Diosc.Hist.": "Dioscorides Historicus"}, set(), set()) == [
        ("LSJ", "Dioscorides Historicus", [], ["Diosc.Hist."]),
    ]


def test_a_bracket_whose_entries_name_another_writer_is_unassigned():
    assert unsupported_brackets({"Olymp.": "0004"}, [("Olympiodorus", "Olymp.", [])], {"0004": "Diogenes Laertius"}) == {"Olymp."}


def test_a_bracket_shared_with_a_writer_of_the_same_name_is_kept():
    items = [("Apollodorus", "Apollod.", []), ("Apollodorus Damascenus", "Apollod.", [])]

    assert unsupported_brackets({"Apollod.": "0548"}, items, {"0548": "Pseudo Apollodorus"}) == set()


def test_a_short_word_of_a_name_does_not_match_a_longer_name():
    assert unsupported_brackets({"Ab.": "0001"}, [("Theognis", "Ab.", [])], {"0001": "Philostratus the Younger"}) == {"Ab."}


def test_a_latin_form_of_the_writers_name_keeps_the_bracket():
    assert unsupported_brackets({"Hom.": "0012"}, [("Homerus", "Hom.", [])], {"0012": "Homer"}) == set()


def test_transliterated_names_of_one_writer_keep_the_bracket():
    assert unsupported_brackets({"Arist.": "0086"}, [("Aristoteles", "Arist.", [])], {"0086": "Aristotle"}) == set()
    assert unsupported_brackets({"Ptol.": "0363"}, [("Ptolemaeus", "Ptol.", [])], {"0363": "Claudius Ptolemy"}) == set()
    assert unsupported_brackets({"Onos.": "0648"}, [("Onosander (Onasander)", "Onos.", [])], {"0648": "Onasander"}) == set()


def test_a_name_of_two_letters_matches_itself():
    assert unsupported_brackets({"Is.": "0017"}, [("Isaeus", "Is.", [])], {"0017": "Isaeus"}) == set()


def test_a_bracket_two_writers_share_is_ambiguous_unless_the_legend_chooses():
    items = [("Alexis", "Alex.", []), ("Alexander", "Alex.", [])]

    assert ambiguous_brackets(items, {}) == {"Alex."}
    assert ambiguous_brackets(items, {"Alex.": "Alexander"}) == set()


def test_two_epithets_of_one_name_are_not_ambiguous():
    assert ambiguous_brackets([("Oppianus Anazarbensis", "Opp.", []), ("Oppianus Apamensis", "Opp.", [])], {}) == set()


def test_a_writer_no_row_holds_gets_a_row_named_as_lsj_names_him():
    full_names = {"Dsc.": ["Dioscorides Medicus"], "Tim.": ["Timaeus Grammaticus", "Timotheus Lyricus"]}
    legend = {"Tim.": "Timotheus Lyricus"}

    assert lsj_rows(full_names, legend, set(), set()) == [
        ("LSJ", "Dioscorides Medicus", [], ["Dsc."]),
        ("LSJ", "Timotheus Lyricus", [], ["Tim."]),
    ]
    assert lsj_rows(full_names, legend, {"Dsc.", "Tim."}, set()) == []


def test_writers_of_a_shared_bracket_get_rows_without_the_bracket():
    full_names = {"Apollon.": ["Apollonius Medicus", "Apollonius Sophista"]}

    assert lsj_rows(full_names, {}, set(), {"Apollon."}) == [
        ("LSJ", "Apollonius Medicus", [], []),
        ("LSJ", "Apollonius Sophista", [], []),
    ]


def test_writers_that_share_a_first_name_share_one_row():
    full_names = {"Heraclit.": ["Heraclitus", "Heraclitus Paradoxographus", "Heraclitus Philosophus"]}

    assert lsj_rows(full_names, {}, set(), set()) == [("LSJ", "Heraclitus (Paradoxographus/Philosophus)", [], ["Heraclit."])]


def test_a_bracket_its_cache_owner_does_not_name_is_unassigned():
    assert unsupported_brackets({"Lib.": "2200"}, [("Libanius", "Lib.", [])], {"2200": "Aphthonius"}) == {"Lib."}


def test_a_tlg_id_without_a_diorisis_name_takes_no_bracket():
    assert unsupported_brackets({"Aphth.": "2200"}, [("Aphthonius", "Aphth.", [])], {}) == {"Aphth."}


def test_two_writers_spelled_alike_but_named_differently_are_ambiguous():
    items = [("Perses", "Pers.", []), ("Persius", "Pers.", [])]

    assert ambiguous_brackets(items, {}) == {"Pers."}


def test_a_citation_after_a_capitalised_word_is_not_its_writers():
    assert ancient_authors.cited_writers("LXX Is. 5.2") == frozenset({"Septuaginta"})
    assert ancient_authors.cited_writers("Is. 5.2") == frozenset({"Isaeus"})


def test_a_bare_title_after_its_writers_citation_is_that_writers_title():
    aristophanes = ancient_authors.owner_of("Ar.").name
    lysias = ancient_authors.owner_of("Lys.").name

    assert ancient_authors.cited_writers("Ar. Nu. 551, Lys. 20") == frozenset({aristophanes})
    assert ancient_authors.cited_writers("Ar. Nu. 551, Lys. 1.48") == frozenset({aristophanes, lysias})


def test_a_capitalised_prefix_blocks_the_citation_after_it():
    assert ancient_authors.cited_writers("ABC Il. 5") == frozenset()
    assert ancient_authors.cited_writers("Il. 5") == frozenset({ancient_authors.owner_of("Il.").name})


def test_an_unowned_abbreviation_credits_no_writer():
    assert ancient_authors.cited_writers("Qq. 3") == frozenset()


def test_no_owners_means_no_irregular_citation_pattern(monkeypatch):
    monkeypatch.setattr(ancient_authors, "_owners", lambda: {})
    ancient_authors._irregular_citation.cache_clear()
    try:
        assert ancient_authors._irregular_citation() is None
        assert ancient_authors.cited_writers("Il. 5 with no owners") == frozenset()
    finally:
        ancient_authors._irregular_citation.cache_clear()


def test_bare_pers_and_heracl_name_no_writer():
    assert ancient_authors.owner_of("Pers.") is None
    assert ancient_authors.owner_of("Heracl.") is None


def test_a_bare_ph_with_one_number_is_philoctetes_not_philo():
    philo = ancient_authors.owner_of("Ph.").name

    assert ancient_authors.cited_writers("S. Ant. 1188, Ph. 205") == frozenset({ancient_authors.owner_of("S.").name})
    assert ancient_authors.cited_writers("Ph. 1.270") == frozenset({philo})


def test_the_septuagint_is_credited_by_book_and_chapter():
    septuagint = ancient_authors.owner_of("LXX").name

    assert ancient_authors.cited_writers("LXX Ge. 49.19") == frozenset({septuagint})
    assert ancient_authors.cited_writers("LXX 1 Ch. 29.22, al.") == frozenset({septuagint})
    assert ancient_authors.cited_writers("LXX Is. 37.31") == frozenset({septuagint})
    assert ancient_authors.cited_writers("LXX or NT") == frozenset()


def test_an_abbreviation_without_a_final_period_or_with_a_space_is_credited():
    assert ancient_authors.cited_writers("Antipho 2.1.5") == frozenset({ancient_authors.owner_of("Antipho").name})
    assert ancient_authors.cited_writers("EM 172.34") == frozenset({ancient_authors.owner_of("EM").name})
    assert ancient_authors.cited_writers("Crates Com. 2") == frozenset({ancient_authors.owner_of("Crates Com.").name})
    assert ancient_authors.cited_writers("Ps.-Phoc. 95") == frozenset({ancient_authors.owner_of("Ps.-Phoc.").name})
    assert ancient_authors.cited_writers("Aët. 16.89") == frozenset({ancient_authors.owner_of("Aët.").name})


def test_an_irregular_citation_credits_its_passage_to_the_writer():
    antiphon = ancient_authors.owner_of("Antipho").name

    assert ancient_authors.credited_for("Antipho 2.1.5", "2.1.5") == frozenset({antiphon})
    assert ancient_authors.credited_for("Antipho Or. 2.1.5", "2.1.5") == frozenset({antiphon})
    assert ancient_authors.credited_for("EM 172.34", "172.34") == frozenset({ancient_authors.owner_of("EM").name})


def test_a_commentary_credits_its_commentator_not_the_work():
    assert ancient_authors.cited_writers("Herm. in Phdr. p.93") == frozenset({ancient_authors.owner_of("Herm.").name})
    assert ancient_authors.cited_writers("Simp. in Ph. 25.16") == frozenset({ancient_authors.owner_of("Simp.").name})
    assert ancient_authors.cited_writers("Choerob. in Theod. 323") == frozenset({ancient_authors.owner_of("Choerob.").name})
    assert ancient_authors.cited_writers("(in E. Hipp. 31)") == frozenset({ancient_authors.owner_of("E.").name})


def test_a_stephanus_page_after_plato_is_plato_not_alcaeus():
    assert ancient_authors.cited_writers("Pl. Ti. 23d; Alc. 1.118b") == frozenset({ancient_authors.owner_of("Pl.").name})


def test_theodorus_the_epigrammatist_owns_no_abbreviation():
    assert ancient_authors.owner_of("Theod.") is None


def test_philo_judaeus_shares_a_row_with_philo_mechanicus():
    assert "Judaeus" in ancient_authors.owner_of("Ph.").name


def test_a_front_name_of_another_writer_is_not_attached_to_the_row():
    names, _works = front_matter_by_tlg(
        [("Alexis", "Alex.", []), ("Alexander", "Alex.", [])], {"Alex.": "0402"}, {}, {"0402": "Alexander"}
    )

    assert names == {"0402": ["Alexander"]}


def test_a_front_entry_is_skipped_when_the_legend_names_another_writer_for_its_bracket():
    items = [("Callias", "Call.", []), ("Callimachus", "Call.", ["Call.Epicus"])]

    names, _works = front_matter_by_tlg(items, {"Call.": "0533"}, {"Call.": "Callimachus"}, {"0533": "Callimachus"})

    assert names == {"0533": ["Callimachus"]}


@pytest.mark.skipif(
    not (generator.FRONT_MATTER.exists() and generator.TLG_MAP.exists()),
    reason="needs the local LSJ front matter and TLG map cache, which git does not hold",
)
def test_the_committed_writer_table_is_what_the_generator_writes(tmp_path, monkeypatch):
    regenerated = tmp_path / "ancient-authors.tsv"
    monkeypatch.setattr(generator, "TABLE", regenerated)  # main() writes the TABLE name it imported, so patch the script's name

    generator.main()

    assert regenerated.read_bytes() == ancient_authors.TABLE.read_bytes()
