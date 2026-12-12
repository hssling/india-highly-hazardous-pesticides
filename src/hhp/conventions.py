"""Criteria 5 to 7: Stockholm Annex A or B, Rotterdam Annex III, Montreal Protocol (spec 3).

Stockholm Annex D "all criteria" cannot be assessed from a list and is not used. A match is made on CAS number first
and on the normalised name second. A Rotterdam entry for a formulation only is reported with formulation_only=True.
"""
import re

import pandas as pd

CRITERION = {"stockholm": "c5", "rotterdam": "c6", "montreal": "c7"}


def _norm(text):
    return re.sub(r"[^a-z0-9]+", " ", str(text).lower()).strip()


def _cas(key, ids):
    hit = ids.loc[ids["pesticide_key"] == key, "cas"]
    return "" if hit.empty or pd.isna(hit.iloc[0]) else str(hit.iloc[0]).strip()


def convention_hits_detail(active_key, lists, ids):
    """Matching list rows for an active, as dicts with convention, annex, substance, entry_type, formulation_only."""
    cas = _cas(active_key, ids)
    key = _norm(active_key)
    out = []
    for row in lists.to_dict("records"):
        name = _norm(row["substance"])
        by_cas = bool(cas) and cas == str(row["cas"]).strip()
        by_name = name == key or name.startswith(key + " ") or name.startswith(key + "(")
        if row["convention"] == "stockholm" and not row["annex"].endswith(("A", "B")):
            continue
        if by_cas or by_name:
            out.append({"convention": row["convention"], "annex": row["annex"], "substance": row["substance"],
                        "entry_type": row["entry_type"], "formulation_only": row["entry_type"] == "formulation"})
    return out


def convention_hits(active_key, lists, ids):
    """States for criteria 5 to 7: met, or not_met_on_source."""
    found = {CRITERION[h["convention"]] for h in convention_hits_detail(active_key, lists, ids)}
    return {c: "met" if c in found else "not_met_on_source" for c in ("c5", "c6", "c7")}
