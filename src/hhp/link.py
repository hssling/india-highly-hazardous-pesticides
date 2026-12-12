"""Link the main HHP set to the study 24 census (crops, food-use pairs, residue-limit gaps) and EU approval status.

A food pair is a study 24 registered food pair: category registered_no_mrl or registered_with_mrl (1,689 in total,
915 without a limit). A salt shares its parent's census rows; totals count a shared parent once.
"""
import pandas as pd

FOOD = ("registered_no_mrl", "registered_with_mrl")
CRITERIA = ["c1", "c2", "c3", "c4", "c5", "c6", "c7"]


def census_key_map(keys, census_keys, synonyms):
    """Universe key -> census key: itself, else its parent_for_mrl; absent if neither is in the census."""
    parent = dict(zip(synonyms["iso_name"].str.lower(), synonyms["parent_for_mrl"].str.lower()))
    out = {}
    for key in keys:
        if key in census_keys:
            out[key] = key
        elif parent.get(key) in census_keys:
            out[key] = parent[key]
    return out


def hhp_register(classification, census, synonyms, eu):
    """One row per main-set active: criteria met, EU status, use group and census counts (zeros if none)."""
    main = classification[classification["in_main_set"].astype(str) == "True"]
    km = census_key_map(main["active_key"], set(census["pesticide_key"]), synonyms)
    shared = pd.Series(km).value_counts()
    food = census[census["category"].isin(FOOD)]
    rows = []
    for r in main.to_dict("records"):
        key, ckey = r["active_key"], km.get(r["active_key"])
        pairs = food[food["pesticide_key"] == ckey] if ckey else food.iloc[0:0]
        groups = census.loc[census["pesticide_key"] == ckey, "pclass"].dropna() if ckey else pd.Series(dtype=str)
        rows.append({"active_key": key, "status": r["status"], "on_registered": r["on_registered"],
                     "criteria_met": ", ".join(c for c in CRITERIA if r[c] == "met"),
                     "eu_status": eu.get(key, "unknown"),
                     "use_group": groups.mode().iloc[0] if len(groups) else "not in census",
                     "census_key": ckey or "", "parent_shared": bool(ckey and shared[ckey] > 1),
                     "n_crops": int(pairs["crop_key"].nunique()), "n_food_pairs": len(pairs),
                     "n_pairs_no_limit": int((pairs["category"] == "registered_no_mrl").sum())})
    return pd.DataFrame(rows)


def pair_totals(register):
    """Totals over a register table, counting each census key once."""
    once = register[register["census_key"] != ""].drop_duplicates("census_key")
    return {"n_food_pairs": int(once["n_food_pairs"].sum()), "n_pairs_no_limit": int(once["n_pairs_no_limit"].sum()),
            "n_crops": None}


def eu_status(keys, study25_hazard, key_map, export):
    """EU approval status: the study 25 value where it has one, else the EU export by exact name; never guessed.

    `export` maps a lower-case substance name to the set of its status strings; Approved wins over Pending over
    Not approved when a name has several entries.
    """
    old = study25_hazard.set_index("pesticide_key")["eu_approved"]
    out = {}
    for key in keys:
        value = old.get(key_map.get(key)) if key_map.get(key) is not None else None
        if value is None or pd.isna(value):
            seen = export.get(key.lower())
            value = ("Approved" if "Approved" in seen else "Pending" if "Pending" in seen else "Not approved") \
                if seen else "unknown"
        out[key] = value
    return out
