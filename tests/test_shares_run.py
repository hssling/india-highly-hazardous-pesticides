from pathlib import Path

import pandas as pd
import pytest

from hhp.consumption import share_sets
from hhp.dppqs import read_table

ROOT = Path(__file__).resolve().parents[1]
SYN = pd.DataFrame([(n, n.lower(), n.lower(), "active", "") for n in ("Alpha", "Beta", "Gamma")],
                   columns=["name_raw", "iso_name", "parent_for_mrl", "kind", "source"])


def _table():
    rows = []
    for year in ("2021-22", "2022-23", "2023-24", "2024-25", "2025-26"):
        for name, v in (("Alpha", 10.0), ("Alpha + Beta", 5.0), ("Beta", 100.0), ("Gamma", 20.0), ("Mystery", 1.0)):
            rows.append({"row": 1, "name": name, "group": "i", "section": "chemical", "year": year, "value": v,
                         "reported": True, "provisional": year == "2025-26"})
    return pd.DataFrame(rows)


def test_one_row_per_set_and_year_with_bounds_ordered():
    out = share_sets(_table(), {"c1": {"alpha"}, "main": {"alpha", "gamma"}}, SYN, overrides=pd.DataFrame(
        columns=["name_raw", "active_key", "reason"]))
    assert set(out["set"]) == {"c1", "main"} and len(out) == 10
    assert (out["lower_t"] <= out["upper_t"]).all()
    c1 = out[(out["set"] == "c1") & (out["year"] == "2021-22")].iloc[0]
    assert (c1["lower_t"], c1["upper_t"], c1["unmatched_t"]) == (10.0, 15.0, 1.0)


def test_main_set_share_is_at_least_each_member_set():
    out = share_sets(_table(), {"c1": {"alpha"}, "c2": {"gamma"}, "main": {"alpha", "gamma"}}, SYN,
                     overrides=pd.DataFrame(columns=["name_raw", "active_key", "reason"]))
    for year, g in out.groupby("year"):
        main = g[g["set"] == "main"].iloc[0]
        assert main["upper_t"] >= g[g["set"] != "main"]["upper_t"].max()


def test_real_outputs_when_present():
    f = ROOT / "outputs" / "consumption_share.csv"
    if not f.exists():
        pytest.skip("run src/06_shares.py first")
    s = pd.read_csv(f)
    assert (s["lower_t"] <= s["upper_t"] + 1e-9).all()
    main = s[s["set"] == "main_set"]
    assert set(main.loc[~main["provisional"], "year"]) == {"2021-22", "2022-23", "2023-24", "2024-25"}
    assert main.loc[main["provisional"], "year"].tolist() == ["2025-26"]
    for year, g in s.groupby("year"):
        others = g[~g["set"].isin(["main_set", "main_set_plus_formulation_only"])]
        assert g[g["set"] == "main_set"]["upper_t"].iloc[0] >= others["upper_t"].max() - 1e-9
        assert g[g["set"] == "main_set_plus_formulation_only"]["upper_t"].iloc[0] >= g[g["set"] == "main_set"]["upper_t"].iloc[0]
