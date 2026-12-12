"""Read the PAN International list, match it to the universe and compare with the FAO/WHO main set."""
from pathlib import Path

import pandas as pd

from hhp.pan import compare
from hhp.pan_read import pan_keys, read_pan_names

ROOT = Path(__file__).resolve().parents[1]
D, OUT = ROOT / "data", ROOT / "outputs"


def main():
    rows = read_pan_names(ROOT / "data_raw" / "pan_hhp_list_2024.pdf")
    pd.DataFrame(rows).to_csv(OUT / "pan_names.csv", index=False)
    cls = pd.read_csv(OUT / "classification.csv", keep_default_na=False)
    universe = cls[["active_key"]]
    syn = pd.read_csv(D / "study24" / "pesticide_synonyms.csv")
    aliases = pd.read_csv(D / "pan_aliases.csv")
    keys, unmatched = pan_keys([r["name"] for r in rows], universe, syn, aliases)
    ours = set(cls.loc[cls["in_main_set"].astype(str) == "True", "active_key"])
    res = compare(ours, keys, pd.read_csv(D / "pan_counts.csv"))
    out = [{"group": g, "active_key": k} for g in ("both", "ours_only", "pan_only") for k in sorted(res[g])]
    out += [{"group": "pan_name_unmatched_in_universe", "active_key": n} for n in unmatched]
    pd.DataFrame(out).to_csv(OUT / "pan_comparison.csv", index=False)
    in_univ = keys
    registered = set(cls.loc[cls["on_registered"].astype(str) == "True", "active_key"])
    summary = {"pan_rows_read": len(rows), "pan_last_row_number": max(r["row"] for r in rows),
               "pan_matched_to_universe": len(keys), "pan_unmatched_names": len(unmatched),
               "ours_main_set": len(ours), "both": len(res["both"]), "ours_only": len(res["ours_only"]),
               "pan_only_in_universe": len(res["pan_only"]),
               "pan_in_registered": len(in_univ & registered), "ours_in_registered": len(ours & registered),
               "both_in_registered": len(res["both"] & registered)}
    pd.DataFrame([summary]).to_csv(OUT / "pan_summary.csv", index=False)
    print(summary)


if __name__ == "__main__":
    main()
