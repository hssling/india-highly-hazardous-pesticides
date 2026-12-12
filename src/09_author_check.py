"""Draw the 60-cell check sample.

Writes outputs/author_check_blind.csv (active_key, criterion only; for an independent re-reading from the archived
documents) and outputs/author_check_key.csv (with our state). After the blind answers are saved as
outputs/author_check_blind_answers.csv, run with --compare to write outputs/author_check_summary.csv and the
disagreement list.
"""
import sys
from pathlib import Path

import pandas as pd

from hhp.check import compare_answers, draw_sample

OUT = Path(__file__).resolve().parents[1] / "outputs"


def main():
    if "--compare" in sys.argv:
        key = pd.read_csv(OUT / "author_check_key.csv", keep_default_na=False)
        ans = pd.read_csv(OUT / "author_check_blind_answers.csv", keep_default_na=False)
        res = compare_answers(key, ans)
        res["disagreements"].to_csv(OUT / "author_check_disagreements.csv", index=False)
        cls = pd.read_csv(OUT / "classification.csv", keep_default_na=False)
        now = key[["active_key", "criterion"]].assign(state=[cls.set_index("active_key").at[a, c]
                                                            for a, c in zip(key["active_key"], key["criterion"])])
        after = compare_answers(now, ans)
        after["disagreements"].to_csv(OUT / "author_check_disagreements_after_fixes.csv", index=False)
        pd.DataFrame([{"n_checked": res["n_checked"], "n_disagree": res["n_disagree"],
                       "n_disagree_after_fixes": after["n_disagree"]}]).to_csv(OUT / "author_check_summary.csv", index=False)
        print(res["n_checked"], "checked;", res["n_disagree"], "disagree first pass;", after["n_disagree"], "after fixes")
        return
    cls = pd.read_csv(OUT / "classification.csv", keep_default_na=False)
    sample = draw_sample(cls)
    sample.to_csv(OUT / "author_check_key.csv", index=False)
    sample[["active_key", "criterion"]].sample(frac=1, random_state=7).to_csv(OUT / "author_check_blind.csv", index=False)
    print(len(sample), "cells;", sample["criterion"].value_counts().to_dict())


if __name__ == "__main__":
    main()
