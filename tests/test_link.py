from pathlib import Path

import pandas as pd
import pytest

from hhp.link import census_key_map, eu_status, hhp_register, pair_totals

CLS = pd.DataFrame({
    "active_key": ["aldrin", "paraquat dichloride", "paraquat dimetilsulfate", "noncensus", "bio"],
    "status": ["registered", "registered", "registered", "registered", "registered"],
    "kind": ["active"] * 4 + ["biological"], "on_registered": [True] * 5,
    "c1": ["met", "met", "met", "met", "not_classified"], "c2": ["not_met_on_source"] * 5,
    "c3": ["not_met_on_source"] * 5, "c4": ["not_met_on_source"] * 5, "c5": ["met", "not_met_on_source",
    "not_met_on_source", "not_met_on_source", "not_classified"], "c6": ["not_met_on_source"] * 4 + ["not_classified"],
    "c7": ["not_met_on_source"] * 4 + ["not_classified"], "in_main_set": [True, True, True, True, False]})
CENSUS = pd.DataFrame({
    "pesticide_key": ["aldrin", "aldrin", "aldrin", "paraquat", "paraquat"],
    "crop_key": ["wheat", "rice", "ornamental", "rice", "tea"],
    "category": ["registered_no_mrl", "registered_with_mrl", None, "registered_no_mrl", "registered_with_mrl"],
    "stratum": ["field_crop", "field_crop", "non_food", "field_crop", "field_crop"],
    "pclass": ["insecticide"] * 3 + ["herbicide"] * 2, "registered_pesticide": [True] * 5})
SYN = pd.DataFrame([("PQ", "paraquat dichloride", "paraquat", "active", ""),
                    ("PQ2", "paraquat dimetilsulfate", "paraquat", "active", ""),
                    ("A", "aldrin", "aldrin", "active", "")],
                   columns=["name_raw", "iso_name", "parent_for_mrl", "kind", "source"])


def test_salts_share_their_parent_census_rows_and_are_flagged():
    km = census_key_map(CLS["active_key"], set(CENSUS["pesticide_key"]), SYN)
    assert km["paraquat dichloride"] == "paraquat" and km["paraquat dimetilsulfate"] == "paraquat"
    assert km["aldrin"] == "aldrin" and "noncensus" not in km


def test_register_counts_food_pairs_crops_and_gaps():
    r = hhp_register(CLS, CENSUS, SYN, {}).set_index("active_key")
    assert r.loc["aldrin", "n_food_pairs"] == 2 and r.loc["aldrin", "n_crops"] == 2
    assert r.loc["aldrin", "n_pairs_no_limit"] == 1 and r.loc["aldrin", "use_group"] == "insecticide"
    assert r.loc["aldrin", "criteria_met"] == "c1, c5"


def test_active_without_census_pairs_gets_zeros_not_nan():
    r = hhp_register(CLS, CENSUS, SYN, {}).set_index("active_key")
    assert r.loc["noncensus", ["n_food_pairs", "n_crops", "n_pairs_no_limit"]].tolist() == [0, 0, 0]
    assert r.loc["noncensus", "use_group"] == "not in census"
    assert "bio" not in r.index  # only the main set


def test_pair_totals_do_not_double_count_a_shared_parent():
    r = hhp_register(CLS, CENSUS, SYN, {})
    t = pair_totals(r)
    assert t["n_food_pairs"] == 4 and t["n_pairs_no_limit"] == 2  # aldrin 2 + paraquat 2 once


def test_eu_status_prefers_study25_then_export_and_never_guesses():
    s25 = pd.DataFrame({"pesticide_key": ["aldrin"], "eu_approved": ["Not approved"]})
    export = {"newtox": {"Approved", "Not approved"}, "other": {"Not approved"}, "pend": {"Pending"}}
    out = eu_status(["aldrin", "newtox", "other", "pend", "ghost"], s25, {"aldrin": "aldrin"}, export)
    assert out == {"aldrin": "Not approved", "newtox": "Approved", "other": "Not approved", "pend": "Pending",
                   "ghost": "unknown"}


ROOT = Path(__file__).resolve().parents[1]


def test_real_census_totals_match_study24():
    f = ROOT / "outputs" / "hhp_register.csv"
    if not f.exists():
        pytest.skip("run src/05_link_census.py first")
    c = pd.read_csv(ROOT / "data" / "study24" / "census_pairs.csv")
    reg = c[c["category"].isin(["registered_no_mrl", "registered_with_mrl"])]
    assert len(reg) == 1689 and (reg["category"] == "registered_no_mrl").sum() == 915
