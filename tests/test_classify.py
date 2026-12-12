from pathlib import Path

import pandas as pd
import pytest

from hhp.classify import classify_all

LISTS = pd.DataFrame([
    ("stockholm", "Annex A", "Aldrin", "309-00-2", "chemical", "stockholm_annexes", "x"),
    ("rotterdam", "Annex III", "Thiram (dust formulation)", "137-26-8", "formulation", "rotterdam_annex3", "x"),
    ("montreal", "Annex E Group I", "Methyl bromide", "74-83-9", "chemical", "montreal_controlled", "x"),
], columns=["convention", "annex", "substance", "cas", "entry_type", "source_id", "locator"])
IDS = pd.DataFrame({"pesticide_key": ["aldrin", "thiram", "plain"], "cas": ["309-00-2", "137-26-8", "9-9-9"]})
UNI = pd.DataFrame({
    "active_key": ["aldrin", "thiram", "plain", "methyl bromide", "bio b", "ghost"],
    "on_registered": [False, True, True, True, True, False],
    "banned_category": ["banned", "", "", "", "", "refused"],
    "kind": ["active", "active", "active", "active", "biological", "active"],
    "status": ["banned", "registered", "registered", "registered", "registered", "refused"]})
HAZ = pd.DataFrame({
    "active_key": ["aldrin", "thiram", "plain", "methyl bromide", "bio b", "ghost"],
    "clp_carc": ["", "", "", "", "1B", ""], "clp_muta": [""] * 6, "clp_repr": ["", "", "1B", "", "", ""],
    "who_class": ["Ia", "II", "III", float("nan"), "Ib", float("nan")],
    "n_sources_assessed": [3, 2, 2, 1, 2, 0]})


def _c():
    return classify_all(UNI, HAZ, IDS, LISTS).set_index("active_key")


def test_main_set_excludes_formulation_only_and_biologicals():
    c = _c()
    assert bool(c.loc["aldrin", "in_main_set"]) and bool(c.loc["plain", "in_main_set"])
    assert c.loc["thiram", "c6"] == "met_formulation_only" and not c.loc["thiram", "in_main_set"]
    assert bool(c.loc["thiram", "met_formulation_only_c6"])
    assert not c.loc["bio b", "in_main_set"] and c.loc["bio b", "c1"] == "not_classified"
    assert c.loc["bio b", "c6"] == "not_classified"


def test_one_row_per_active_and_states_add_up():
    out = classify_all(UNI, HAZ, IDS, LISTS)
    assert out["active_key"].is_unique and len(out) == len(UNI)
    for c in ("c1", "c2", "c3", "c4", "c5", "c6", "c7"):
        assert out[c].isin(["met", "met_formulation_only", "not_met_on_source", "not_classified",
                            "not_matched"]).all()


def test_unmatched_active_is_never_called_not_met_for_clp():
    c = _c()
    assert c.loc["ghost", "c2"] == "not_matched" and c.loc["ghost", "c1"] == "not_classified"
    assert not c.loc["ghost", "in_main_set"]


def test_criteria_and_counts():
    c = _c()
    assert c.loc["aldrin", "c1"] == "met" and c.loc["aldrin", "c5"] == "met" and c.loc["aldrin", "n_met"] == 2
    assert c.loc["plain", "c4"] == "met" and c.loc["methyl bromide", "c7"] == "met"
    assert c.loc["methyl bromide", "c1"] == "not_classified"


def test_sources_lists_each_hit():
    assert "stockholm:Annex A" in _c().loc["aldrin", "sources"]


ROOT = Path(__file__).resolve().parents[1]


def test_known_real_cases():
    f = ROOT / "outputs" / "classification.csv"
    if not f.exists():
        pytest.skip("run src/03_classify.py first")
    c = pd.read_csv(f).set_index("active_key")
    assert len(c) == 443 and c.index.is_unique
    assert c.loc["aldrin", "c5"] == "met" and c.loc["endosulfan", "c5"] == "met"
    assert c.loc["camphechlor", "c5"] == "met" and c.loc["methyl bromide", "c7"] == "met"
    assert c.loc["monocrotophos", "c6"] == "met" and c.loc["monocrotophos", "in_main_set"]
    assert c.loc["thiram", "c6"] == "met_formulation_only"
    assert not c.loc["chlorothalonil", ["c5", "c6", "c7"]].eq("met").any()
    assert c.loc["paraquat dichloride", "origin"] == "study25"


def test_curated_matches_resolve_real_source_names():
    f = ROOT / "outputs" / "classification.csv"
    if not f.exists():
        pytest.skip("run src/03_classify.py first")
    c = pd.read_csv(f).set_index("active_key")
    assert c.loc["ethylene dibromide", "c2"] == "met"          # ECHA 1,2-dibromoethane, Carc. 1B
    assert c.loc["chlorbenzilate", "c6"] == "met"              # Rotterdam chlorobenzilate (alias)
    assert c.loc["bispyribac-sodium", "c1"] == "not_met_on_source"  # WHO "Bispyribac", class III
    cur = pd.read_csv(ROOT / "data" / "curated_matches.csv")
    assert cur["reason"].str.len().gt(5).all() and not cur.duplicated(["active_key", "source_id"]).any()
