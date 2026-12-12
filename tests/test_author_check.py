from pathlib import Path

import pandas as pd
import pytest

from hhp.check import compare_answers, draw_sample

ROOT = Path(__file__).resolve().parents[1]


def _cls():
    rows = []
    for i in range(80):
        rows.append({"active_key": f"a{i}", "c1": ["met", "not_met_on_source", "not_classified"][i % 3],
                     "c2": ["met", "not_met_on_source", "not_matched"][i % 3],
                     "c3": "not_met_on_source", "c4": "met" if i % 5 == 0 else "not_met_on_source",
                     "c5": "met" if i % 7 == 0 else "not_met_on_source",
                     "c6": ["met", "met_formulation_only", "not_met_on_source"][i % 3],
                     "c7": "met" if i == 1 else "not_met_on_source"})
    return pd.DataFrame(rows)


def test_sample_is_seeded_stratified_and_sized():
    a, b = draw_sample(_cls(), seed=30), draw_sample(_cls(), seed=30)
    assert a.equals(b) and len(a) == 60 and not a.duplicated(["active_key", "criterion"]).any()
    assert {"c1", "c2", "c3", "c4", "c5", "c6", "c7"} >= set(a["criterion"])
    assert (a["criterion"] == "c1").sum() >= 10 and a["criterion"].isin(["c5", "c6", "c7"]).sum() >= 18
    assert (a["state"] == "not_matched").sum() >= 5


def test_comparison_reports_each_disagreement():
    key = pd.DataFrame({"active_key": ["x", "y"], "criterion": ["c1", "c5"], "state": ["met", "not_met_on_source"]})
    ans = pd.DataFrame({"active_key": ["x", "y"], "criterion": ["c1", "c5"], "state": ["met", "met"],
                        "locator": ["p1", "p2"]})
    res = compare_answers(key, ans)
    assert res["n_checked"] == 2 and res["n_disagree"] == 1
    assert res["disagreements"].iloc[0]["active_key"] == "y"


def test_blind_file_has_no_state_column():
    f = ROOT / "outputs" / "author_check_blind.csv"
    if not f.exists():
        pytest.skip("run src/09_author_check.py first")
    assert list(pd.read_csv(f).columns) == ["active_key", "criterion"]
