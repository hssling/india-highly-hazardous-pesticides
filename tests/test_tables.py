from pathlib import Path

import pandas as pd
import pytest

from hhp.tables import STATUS_GROUPS, active_tonnage, table1

ROOT = Path(__file__).resolve().parents[1]
CLS = pd.DataFrame({
    "active_key": list("abcdef"),
    "status": ["registered", "registered_with_banned_formulation", "restricted_registered", "banned", "refused",
               "withdrawn"],
    "kind": ["active"] * 6,
    "c1": ["met", "met", "not_met_on_source", "not_classified", "met", "not_met_on_source"],
    "c2": ["not_met_on_source", "not_matched", "met", "not_met_on_source", "not_matched", "not_met_on_source"],
    "c3": ["not_met_on_source"] * 6, "c4": ["not_met_on_source"] * 6, "c5": ["not_met_on_source"] * 6,
    "c6": ["met_formulation_only", "not_met_on_source", "not_met_on_source", "met", "not_met_on_source",
           "not_met_on_source"],
    "c7": ["not_met_on_source"] * 6,
    "in_main_set": [True, True, True, True, True, False]})


def test_status_groups_cover_every_status_once():
    flat = [s for g in STATUS_GROUPS.values() for s in g]
    assert len(flat) == len(set(flat))
    assert {"registered", "registered_with_banned_formulation", "restricted_registered", "banned", "withdrawn",
            "refused", "banned_formulation_only"} <= set(flat)


def test_table1_counts_by_status_group_and_states_add_up():
    t = table1(CLS).set_index("criterion")
    assert t.loc["c1", "registered"] == 2 and t.loc["c1", "refused"] == 1 and t.loc["c1", "total"] == 3
    assert t.loc["c6", "formulation_only"] == 1 and t.loc["c6", "total"] == 1
    for c in ("c1", "c2", "c6"):
        r = t.loc[c]
        assert r["total"] + r["formulation_only"] + r["not met on source"] + r["not classified"] + r["not matched"] == 6
    assert t.loc["any (main set)", "total"] == 5 and t.loc["any (main set)", "registered"] == 2
    # 'a' meets c1 and is only formulation-only for c6: already in the main set, so not a sensitivity addition
    cls = CLS.assign(met_formulation_only_c6=[True, False, False, False, False, False])
    assert table1(cls).set_index("criterion").loc["any (main set)", "formulation_only"] == 0
    cls = cls.assign(c1=["not_met_on_source"] + list(CLS["c1"][1:]), in_main_set=[False] + list(CLS["in_main_set"][1:]))
    assert table1(cls).set_index("criterion").loc["any (main set)", "formulation_only"] == 1


def test_active_tonnage_splits_single_and_mixture_rows():
    table = pd.DataFrame([{"row": 1, "name": n, "group": "i", "section": "chemical", "year": "2024-25", "value": v,
                           "reported": True, "provisional": False} for n, v in (("Alpha", 10.0), ("Alpha + Beta", 4.0))])
    syn = pd.DataFrame([("Alpha", "alpha", "alpha", "active", ""), ("Beta", "beta", "beta", "active", "")],
                       columns=["name_raw", "iso_name", "parent_for_mrl", "kind", "source"])
    out = active_tonnage(table, syn, pd.DataFrame(columns=["name_raw", "active_key", "reason"]), "2024-25")
    a = out.set_index("active_key")
    assert (a.loc["alpha", "lower_t"], a.loc["alpha", "upper_t"]) == (10.0, 14.0)
    assert (a.loc["beta", "lower_t"], a.loc["beta", "upper_t"]) == (0.0, 4.0)


def test_real_table1_ties_to_classification():
    f = ROOT / "outputs" / "table1.csv"
    if not f.exists():
        pytest.skip("run src/07_tables.py first")
    cls = pd.read_csv(ROOT / "outputs" / "classification.csv", keep_default_na=False)
    t = pd.read_csv(f).set_index("criterion")
    for c in ("c1", "c2", "c3", "c4", "c5", "c6", "c7"):
        assert t.loc[c, "total"] == (cls[c] == "met").sum()
        assert (t.loc[c, ["total", "formulation_only", "not met on source", "not classified", "not matched"]].sum()
                == len(cls))
    assert t.loc["any (main set)", "total"] == (cls["in_main_set"].astype(str) == "True").sum()
    s1 = pd.read_excel(ROOT / "outputs" / "supp_S1.xlsx", sheet_name="classification")
    assert len(s1) == len(cls)


def test_figures_are_1200_dpi_tiff_within_6_75_inches():
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    for name in ("Fig1_consumption", "Fig2_criteria_status"):
        base = ROOT / "outputs" / "figures" / name
        if not base.with_suffix(".tif").exists():
            pytest.skip("run src/08_figures.py first")
        assert base.with_suffix(".eps").exists() and base.with_suffix(".png").exists()
        im = Image.open(base.with_suffix(".tif"))
        assert round(im.info["dpi"][0]) == 1200 and im.size[0] / 1200 <= 6.75
