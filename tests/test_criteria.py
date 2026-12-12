import pandas as pd

from hhp.criteria import assess_hazard, clp_criterion, criterion1, identified


def test_criterion1_only_ia_ib():
    assert [criterion1(x) for x in ("Ia", "Ib", "II", "III", "U", "O")] == \
        ["met", "met", "not_met_on_source", "not_met_on_source", "not_met_on_source", "not_met_on_source"]
    assert criterion1(None) == "not_classified" and criterion1("") == "not_classified"
    assert criterion1(float("nan")) == "not_classified"


def test_clp_1a_1b_met_category_2_not():
    assert clp_criterion("1B", True) == "met" and clp_criterion("1A", True) == "met"
    assert clp_criterion("2", True) == "not_met_on_source"
    assert clp_criterion(None, True) == "not_met_on_source"
    assert clp_criterion(float("nan"), True) == "not_met_on_source"
    assert clp_criterion(None, False) == "not_matched"


def test_several_categories_in_one_cell():
    assert clp_criterion("2; 1B", True) == "met" and clp_criterion("1A 2", True) == "met"
    assert clp_criterion("2; 2", True) == "not_met_on_source"
    assert clp_criterion("11B", True) == "not_met_on_source"  # not a category token


def test_other_hazard_does_not_create_a_match():
    r = assess_hazard({"who_class": "II", "clp_carc": "", "clp_muta": "", "clp_repr": "1B"}, identified=True)
    assert (r["c1"], r["c2"], r["c3"], r["c4"]) == ("not_met_on_source", "not_met_on_source",
                                                    "not_met_on_source", "met")


def test_unidentified_active_is_not_matched_for_clp_but_who_is_independent():
    r = assess_hazard({"who_class": "Ib", "clp_carc": "", "clp_muta": "", "clp_repr": ""}, identified=False)
    assert (r["c1"], r["c2"], r["c3"], r["c4"]) == ("met", "not_matched", "not_matched", "not_matched")


def test_identified_means_a_cas_or_an_assessed_source():
    ids = pd.DataFrame({"pesticide_key": ["a", "b", "c"], "cas": ["1-1-1", "", None]})
    haz = pd.DataFrame({"pesticide_key": ["a", "b", "c"], "n_sources_assessed": [0, 2, 0]})
    assert [identified(k, ids, haz) for k in "abc"] == [True, True, False]
    assert identified("zzz", ids, haz) is False
