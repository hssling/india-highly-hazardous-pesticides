"""Consumption share of rows naming an active that meets a criterion (lower / upper / unmatched bands).

Writes outputs/consumption_share.csv (one row per set and year; 2025-26 is flagged provisional and kept apart in
the paper), outputs/consumption_unmatched_names.csv and outputs/consumption_main_rows.csv (the rows behind the main set).
"""
from pathlib import Path

import pandas as pd

from hhp.consumption import _parts, by_year, load_overrides, share_sets
from hhp.dppqs import read_table
from hhp.status import active_key

ROOT = Path(__file__).resolve().parents[1]
D, OUT, RAW = ROOT / "data", ROOT / "outputs", ROOT / "data_raw"


def main():
    cls = pd.read_csv(OUT / "classification.csv", keep_default_na=False)
    syn = pd.read_csv(D / "study24" / "pesticide_synonyms.csv")
    table = read_table(RAW / "dppqs_pesticidewise_consumption_2021-26.xlsx")
    ovr = load_overrides()
    sets = {c: set(cls.loc[cls[c] == "met", "active_key"]) for c in ("c1", "c2", "c3", "c4", "c5", "c6", "c7")}
    sets["main_set"] = set(cls.loc[cls["in_main_set"].astype(str) == "True", "active_key"])
    sets["main_set_registered"] = set(cls.loc[(cls["in_main_set"].astype(str) == "True")
                                              & (cls["on_registered"].astype(str) == "True"), "active_key"])
    sets["main_set_plus_formulation_only"] = sets["main_set"] | set(
        cls.loc[cls["met_formulation_only_c6"].astype(str) == "True", "active_key"])
    out = share_sets(table, sets, syn, ovr)
    out.to_csv(OUT / "consumption_share.csv", index=False)

    chem = table[(table["section"] == "chemical") & table["reported"]]
    declared = set(pd.read_csv(D / "dppqs_declared_unresolved.csv")["name_raw"])
    rows = []
    for name, g in chem.groupby("name"):
        bad = [p for p in _parts(name) if active_key(p, syn, ovr) is None]
        if bad:
            rows.append({"name": name, "unmatched_parts": "; ".join(bad),
                         "declared_unresolved": all(p in declared for p in bad),
                         **by_year(g)})
    pd.DataFrame(rows).to_csv(OUT / "consumption_unmatched_names.csv", index=False)

    main_keys = sets["main_set"]
    drows = []
    for name, g in chem.groupby("name"):
        keys = [active_key(p, syn, ovr) for p in _parts(name)]
        hit = sorted(k for k in keys if k in main_keys)
        if hit:
            drows.append({"name": name, "main_set_actives": "; ".join(hit), "single_active_row": len(keys) == 1,
                          **by_year(g)})
    pd.DataFrame(drows).to_csv(OUT / "consumption_main_rows.csv", index=False)
    show = out[(out["set"] == "main_set")][["year", "lower_t", "upper_t", "total_chemical_t", "lower_pct", "upper_pct",
                                            "unmatched_t", "provisional"]]
    print(show.round(2).to_string(index=False))
    print(out[(out["year"] == "2024-25")][["set", "lower_pct", "upper_pct"]].round(2).to_string(index=False))


if __name__ == "__main__":
    main()
