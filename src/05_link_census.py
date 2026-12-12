"""Link the main HHP set to the study 24 census and EU approval status: outputs/hhp_register.csv, hhp_totals.csv."""
import json
from pathlib import Path

import pandas as pd

from hhp.link import census_key_map, eu_status, hhp_register, pair_totals
from hhp.match import study25_key_map

ROOT = Path(__file__).resolve().parents[1]
D, OUT, RAW = ROOT / "data", ROOT / "outputs", ROOT / "data_raw"


def main():
    cls = pd.read_csv(OUT / "classification.csv", keep_default_na=False)
    syn = pd.read_csv(D / "study24" / "pesticide_synonyms.csv")
    census = pd.read_csv(D / "study24" / "census_pairs.csv")
    s25 = pd.read_csv(D / "study25" / "pesticide_hazard.csv")
    export = {}
    for line in open(RAW / "eu_active_substances.jsonl", encoding="utf-8"):
        r = json.loads(line)
        export.setdefault(" ".join(str(r["substance_name"]).split()).lower(), set()).add(r["substance_status"])
    keys = list(cls["active_key"])
    eu = eu_status(keys, s25, study25_key_map(keys, syn, set(s25["pesticide_key"])), export)
    reg = hhp_register(cls, census, syn, eu)
    reg.to_csv(OUT / "hhp_register.csv", index=False)
    registered = reg[reg["on_registered"].astype(str) == "True"]
    tot = {"main_set": len(reg), "main_set_registered": len(registered),
           **{f"all_{k}": v for k, v in pair_totals(reg).items() if v is not None},
           **{f"registered_{k}": v for k, v in pair_totals(registered).items() if v is not None},
           "registered_eu_not_approved": int((registered["eu_status"] == "Not approved").sum()),
           "registered_eu_unknown": int((registered["eu_status"] == "unknown").sum()),
           "registered_in_census": int((registered["census_key"] != "").sum())}
    pd.DataFrame([tot]).to_csv(OUT / "hhp_totals.csv", index=False)
    print(tot)


if __name__ == "__main__":
    main()
