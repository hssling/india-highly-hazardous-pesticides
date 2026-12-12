"""Classify every active in the universe against criteria 1 to 7 (frozen analysis plan v1.0)."""
import pandas as pd

from hhp.conventions import convention_hits, convention_hits_detail
from hhp.criteria import assess_hazard, identified

CRITERIA = ["c1", "c2", "c3", "c4", "c5", "c6", "c7"]


def classify_all(universe, hazard, ids, lists):
    """One row per active: status fields, states c1..c7, n_met, in_main_set, met_formulation_only_c6, sources.

    `in_main_set`: any criterion is `met` (never `met_formulation_only`) and the product is not biological.
    Biological products are listed and not classified.
    """
    haz = hazard.set_index("active_key")
    rows = []
    for u in universe.to_dict("records"):
        key = u["active_key"]
        h = haz.loc[key].to_dict() if key in haz.index else {}
        bio = u["kind"] == "biological"
        states = assess_hazard(h, identified(key, ids, hazard), kind=u["kind"])
        if bio:
            states.update({c: "not_classified" for c in ("c5", "c6", "c7")})
            detail = []
        else:
            states.update(convention_hits(key, lists, ids))
            detail = convention_hits_detail(key, lists, ids)
        met = [c for c in CRITERIA if states[c] == "met"]
        src = []
        if states["c1"] == "met":
            src.append("who_hazard_2019")
        if any(states[c] == "met" for c in ("c2", "c3", "c4")):
            src.append("echa_annex_vi")
        src += sorted({f"{d['convention']}:{d['annex']}" for d in detail})
        rows.append({"active_key": key, "origin": h.get("origin", ""), "status": u["status"], "kind": u["kind"],
                     "on_registered": u["on_registered"], "banned_category": u["banned_category"], **states,
                     "n_met": len(met), "in_main_set": bool(met) and not bio,
                     "met_formulation_only_c6": states["c6"] == "met_formulation_only", "sources": "; ".join(src)})
    return pd.DataFrame(rows)
