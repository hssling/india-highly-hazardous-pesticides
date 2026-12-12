"""Table 1 and per-active tonnage for Table 2 (frozen analysis plan, Outputs)."""
import pandas as pd

from hhp.consumption import _parts
from hhp.status import active_key

STATUS_GROUPS = {
    "registered": ["registered", "registered_with_banned_formulation"],
    "restricted": ["restricted_registered"],
    "banned_or_withdrawn": ["banned", "withdrawn", "banned_formulation_only"],
    "refused": ["refused"],
}
CRITERIA = ["c1", "c2", "c3", "c4", "c5", "c6", "c7"]


def table1(cls):
    """Rows c1..c7 and 'any (main set)': actives meeting each criterion by status group, then the state counts."""
    rows = []
    for c in CRITERIA + ["any"]:
        met = cls[cls["in_main_set"].astype(str) == "True"] if c == "any" else cls[cls[c] == "met"]
        row = {"criterion": "any (main set)" if c == "any" else c,
               **{g: int(met["status"].isin(s).sum()) for g, s in STATUS_GROUPS.items()}, "total": len(met)}
        if c == "any":
            only = cls["met_formulation_only_c6"].astype(str) == "True" if "met_formulation_only_c6" in cls else False
            row.update({"formulation_only": int((only & (cls["in_main_set"].astype(str) != "True")).sum())})
            row.update({"not met on source": "", "not classified": "", "not matched": ""})
        else:
            state = cls[c]
            row.update({"formulation_only": int((state == "met_formulation_only").sum()),
                        "not met on source": int((state == "not_met_on_source").sum()),
                        "not classified": int((state == "not_classified").sum()),
                        "not matched": int((state == "not_matched").sum())})
        rows.append(row)
    return pd.DataFrame(rows)


def active_tonnage(table, synonyms, overrides, year):
    """Per active and year: lower_t (rows naming only that active) and upper_t (every row naming it, full weight)."""
    chem = table[(table["section"] == "chemical") & table["reported"] & (table["year"] == year)]
    acc = {}
    for name, value in zip(chem["name"], chem["value"]):
        keys = [active_key(p, synonyms, overrides) for p in _parts(name)]
        for k in {k for k in keys if k}:
            lo, up = acc.get(k, (0.0, 0.0))
            acc[k] = (lo + (value if len(keys) == 1 else 0.0), up + value)
    return pd.DataFrame([{"active_key": k, "lower_t": lo, "upper_t": up} for k, (lo, up) in sorted(acc.items())],
                        columns=["active_key", "lower_t", "upper_t"])
