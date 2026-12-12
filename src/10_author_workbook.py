"""One workbook for the author's batched check (outputs/author_check_workbook.xlsx)."""
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "outputs"


def main():
    cls = pd.read_csv(OUT / "classification.csv", keep_default_na=False)
    key = pd.read_csv(OUT / "author_check_key.csv", keep_default_na=False)
    ans = pd.read_csv(OUT / "author_check_blind_answers.csv", keep_default_na=False)
    now = cls.set_index("active_key")
    sample = key.rename(columns={"state": "our_state_first_pass"}).merge(ans, on=["active_key", "criterion"])
    sample = sample.rename(columns={"state": "blind_state", "locator": "blind_locator", "note": "blind_note"})
    sample["our_state_now"] = [now.at[a, c] for a, c in zip(sample["active_key"], sample["criterion"])]
    sample["author_mark"] = ""
    top = pd.read_csv(OUT / "table2.csv", keep_default_na=False).head(20)
    top = top.merge(cls[["active_key", "sources", "c1", "c2", "c3", "c4", "c5", "c6", "c7"]], on="active_key")
    top["author_mark"] = ""
    nm = cls[(cls[["c2", "c3", "c4"]] == "not_matched").any(axis=1)][["active_key", "status", "kind", "c1"]]
    pan = pd.read_csv(OUT / "pan_comparison.csv", keep_default_na=False)
    pan_only = pan[pan["group"] == "pan_only"].merge(cls[["active_key", "status", "c1", "c2", "c3", "c4", "c5", "c6", "c7"]],
                                                     on="active_key", how="left")
    with pd.ExcelWriter(OUT / "author_check_workbook.xlsx") as xl:
        pd.DataFrame({"Sheet": ["sample_60", "top20_registered", "not_matched", "pan_only_in_register", "pan_unmatched_names"],
                      "What to check": ["Our state and an independent re-reading for 60 cells; mark any cell where the source "
                                        "says otherwise", "Registered actives with the most tonnage: criteria and sources",
                                        "Actives with no source match for criteria 2 to 4: any you can identify?",
                                        "PAN-listed actives on India's lists that meet no criterion here: our state per criterion",
                                        "PAN names with no active in India's lists"]}).to_excel(xl, sheet_name="README", index=False)
        sample.to_excel(xl, sheet_name="sample_60", index=False)
        top.to_excel(xl, sheet_name="top20_registered", index=False)
        nm.to_excel(xl, sheet_name="not_matched", index=False)
        pan_only.to_excel(xl, sheet_name="pan_only_in_register", index=False)
        pan[pan["group"] == "pan_name_unmatched_in_universe"].to_excel(xl, sheet_name="pan_unmatched_names", index=False)
    print(len(sample), len(top), len(nm), len(pan_only))


if __name__ == "__main__":
    main()
