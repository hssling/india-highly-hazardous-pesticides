"""Match actives that study 25 did not cover to the hazard sources, by exact CAS or exact name only (no fuzzy joins).

A name that does not match stays "unmatched" and gets no category. A curated row (data/curated_matches.csv) names
the source's own spelling and the reason.
"""
import pandas as pd

from hhp.readers import match_source, name_key

HAZARD_COLUMNS = ["clp_carc", "clp_muta", "clp_repr", "who_class"]


def _cas_of(key, ids):
    hit = ids.loc[ids["pesticide_key"] == key, "cas"]
    return "" if hit.empty or pd.isna(hit.iloc[0]) else str(hit.iloc[0])


def match_actives(keys, ids, curated, sources):
    """One row per active and source: active_key, source_id, status, locator, values."""
    rows = []
    for key in keys:
        for source_id, records in sources.items():
            status, found = match_source(key, _cas_of(key, ids), records)
            pick = curated[(curated["active_key"] == key) & (curated["source_id"] == source_id)]
            if len(pick):
                wanted = name_key(pick.iloc[0]["source_name"])
                found = [r for r in records if wanted in {name_key(n) for n in (r.name, *r.aliases)}]
                status = "curated" if len(found) == 1 else "unmatched"
            elif status in ("exact_cas", "exact_name"):
                status = "resolved"
            else:
                status, found = ("ambiguous" if status in ("ambiguous", "cas_conflict") else "unmatched"), []
            first = found[0] if found else None
            rows.append({"active_key": key, "source_id": source_id, "status": status,
                         "locator": first.locator if first else "", "values": dict(first.values) if first else {}})
    return pd.DataFrame(rows, columns=["active_key", "source_id", "status", "locator", "values"])


def hazard_table(universe, study25_hazard, new_matches):
    """One row per active in the universe: study 25 rows unchanged, other rows built from the new matches."""
    old = study25_hazard.set_index("pesticide_key")
    rows = []
    for key in universe["active_key"]:
        if key in old.index:
            rows.append({"active_key": key, "origin": "study25",
                         **{c: old.loc[key, c] for c in HAZARD_COLUMNS},
                         "n_sources_assessed": int(old.loc[key, "n_sources_assessed"])})
            continue
        got = new_matches[(new_matches["active_key"] == key) & new_matches["status"].isin(["resolved", "curated"])]
        row = {"active_key": key, "origin": "new", "n_sources_assessed": len(got),
               **{c: "" for c in HAZARD_COLUMNS[:3]}, "who_class": float("nan")}
        for values in got["values"]:
            for c in HAZARD_COLUMNS:
                if c in values:
                    row[c] = values[c]
        rows.append(row)
    return pd.DataFrame(rows, columns=["active_key", "origin", *HAZARD_COLUMNS, "n_sources_assessed"])
