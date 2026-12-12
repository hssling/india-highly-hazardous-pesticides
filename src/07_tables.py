"""Table 1, Table 2, PAN table and Supplementary Table S1 (outputs/table1.csv, table2.csv, pan_table.csv, supp_S1.xlsx)."""
from pathlib import Path

import pandas as pd

from hhp.consumption import load_overrides
from hhp.dppqs import read_table
from hhp.tables import active_tonnage, table1

ROOT = Path(__file__).resolve().parents[1]
D, OUT, RAW = ROOT / "data", ROOT / "outputs", ROOT / "data_raw"


def main():
    cls = pd.read_csv(OUT / "classification.csv", keep_default_na=False)
    syn = pd.read_csv(D / "study24" / "pesticide_synonyms.csv")
    table1(cls).to_csv(OUT / "table1.csv", index=False)
    reg = pd.read_csv(OUT / "hhp_register.csv", keep_default_na=False)
    ton = active_tonnage(read_table(RAW / "dppqs_pesticidewise_consumption_2021-26.xlsx"), syn, load_overrides(),
                         "2024-25").rename(columns={"lower_t": "t_2024_25_single_rows", "upper_t": "t_2024_25_all_rows"})
    t2 = reg[reg["on_registered"].astype(str) == "True"].merge(ton, on="active_key", how="left")
    t2[["t_2024_25_single_rows", "t_2024_25_all_rows"]] = t2[["t_2024_25_single_rows", "t_2024_25_all_rows"]].fillna(0)
    t2["n_criteria"] = t2["criteria_met"].str.count("c")
    t2 = t2.sort_values(["n_criteria", "t_2024_25_all_rows"], ascending=False).drop(columns="n_criteria")
    t2.to_csv(OUT / "table2.csv", index=False)
    pan = pd.read_csv(OUT / "pan_comparison.csv")
    pan.to_csv(OUT / "pan_table.csv", index=False)
    with pd.ExcelWriter(OUT / "supp_S1.xlsx") as xl:
        cls.to_excel(xl, sheet_name="classification", index=False)
        pd.read_csv(OUT / "universe.csv").to_excel(xl, sheet_name="universe_status", index=False)
        t2.to_excel(xl, sheet_name="registered_main_set", index=False)
        pd.read_csv(OUT / "consumption_share.csv").to_excel(xl, sheet_name="consumption_share", index=False)
        pd.read_csv(OUT / "consumption_unmatched_names.csv").to_excel(xl, sheet_name="unmatched_dppqs_names", index=False)
        pan.to_excel(xl, sheet_name="pan_comparison", index=False)
        pd.read_csv(OUT / "pan_names.csv").to_excel(xl, sheet_name="pan_names_read", index=False)
        pd.read_csv(OUT / "classification_sources.csv").to_excel(xl, sheet_name="source_matches_new_actives", index=False)
    print(table1(cls).to_string(index=False))
    print(len(t2), "registered main-set rows")


if __name__ == "__main__":
    main()
