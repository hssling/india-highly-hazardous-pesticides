"""Match the actives study 25 did not cover to WHO 2019 and ECHA Annex VI, then classify against criteria 1 to 7.

Writes outputs/classification.csv, outputs/classification_sources.csv (every source hit with its locator) and
outputs/hazard_table.csv. Matching is by exact CAS or exact name plus data/curated_matches.csv; nothing is fuzzy.
"""
from pathlib import Path

import pandas as pd

from hhp.classify import classify_all
from hhp.match import hazard_table, match_actives, study25_key_map
from hhp.readers import echa_clp_records, who_records
from hhp.sources_ext import eu_cas_ids, who_extra_records, with_alternatives

ROOT = Path(__file__).resolve().parents[1]
D, RAW, OUT = ROOT / "data", ROOT / "data_raw", ROOT / "outputs"


def main():
    universe = pd.read_csv(OUT / "universe.csv", keep_default_na=False)
    syn = pd.read_csv(D / "study24" / "pesticide_synonyms.csv")
    old = pd.read_csv(D / "study25" / "pesticide_hazard.csv", keep_default_na=False, na_values=[""])
    old[["clp_carc", "clp_muta", "clp_repr"]] = old[["clp_carc", "clp_muta", "clp_repr"]].fillna("")
    ids = pd.read_csv(D / "study25" / "pesticide_ids.csv")
    km = study25_key_map(universe["active_key"], syn, set(old["pesticide_key"]))
    new_keys = [k for k, kind in zip(universe["active_key"], universe["kind"]) if k not in km and kind != "biological"]
    ids_eu = pd.concat([ids, eu_cas_ids(new_keys, RAW / "eu_active_substances.jsonl")], ignore_index=True)  # DEV-4
    sources = {"who_hazard_2019": who_records(RAW / "who_hazard_2019.pdf") + who_extra_records(RAW / "who_hazard_2019.pdf"),
               "echa_annex_vi": with_alternatives(echa_clp_records(RAW / "echa_annex_vi.xlsx"))}
    curated = pd.read_csv(D / "curated_matches.csv")
    matches = match_actives(new_keys, ids, curated, sources)
    hazard = hazard_table(universe, old, matches, key_map=km)
    lists = pd.read_csv(D / "convention_lists.csv", dtype=str, keep_default_na=False)
    cls = classify_all(universe.assign(on_registered=universe["on_registered"].astype(str) == "True"), hazard, ids_eu,
                       lists)
    OUT.mkdir(exist_ok=True)
    hazard.to_csv(OUT / "hazard_table.csv", index=False)
    matches.drop(columns="values").to_csv(OUT / "classification_sources.csv", index=False)
    cls.to_csv(OUT / "classification.csv", index=False)
    print(len(cls), "actives; main set", int(cls["in_main_set"].sum()))
    print("matched new actives:", matches[matches.status.isin(['resolved', 'curated'])].groupby('source_id').size().to_dict(),
          "of", len(new_keys))
    for c in ("c1", "c2", "c3", "c4", "c5", "c6", "c7"):
        print(c, cls[c].value_counts().to_dict())


if __name__ == "__main__":
    main()
