"""FAO/WHO HHP criteria 1 to 4 from the study 25 hazard file (spec 3 and 6.2).

States: met; not_met_on_source (the source has no qualifying entry); not_classified (criterion 1 only: no WHO
2019 class); not_matched (the active could not be identified). "Not met on this source" is never "not an HHP".
"""
import re

import pandas as pd

HIGH = {"Ia", "Ib"}
_CATEGORY = re.compile(r"(?<![0-9A-Za-z])1[AB](?![0-9A-Za-z])")


def _blank(value):
    return value is None or (isinstance(value, float) and pd.isna(value)) or str(value).strip() == ""


def criterion1(who_class):
    """Criterion 1: WHO 2019 hazard class Ia or Ib, read on the active ingredient."""
    if _blank(who_class) or str(who_class).strip() == "FM":  # FM: fumigants are not classified by WHO class
        return "not_classified"
    return "met" if str(who_class).strip() in HIGH else "not_met_on_source"


def clp_criterion(category, identified_active):
    """Criteria 2 to 4: EU harmonised category 1A or 1B (any token in the cell); no entry is not met."""
    if not identified_active:
        return "not_matched"
    if _blank(category):
        return "not_met_on_source"
    return "met" if _CATEGORY.search(str(category)) else "not_met_on_source"


def assess_hazard(row, identified, kind="active"):
    """Criteria 1 to 4 for one row of the hazard file. `identified` is False when the name was not resolved.
    Biological products are listed and not classified."""
    if kind == "biological":
        return {c: "not_classified" for c in ("c1", "c2", "c3", "c4")}
    return {"c1": criterion1(row.get("who_class")),
            "c2": clp_criterion(row.get("clp_carc"), identified),
            "c3": clp_criterion(row.get("clp_muta"), identified),
            "c4": clp_criterion(row.get("clp_repr"), identified)}


def identified(key, ids, hazard):
    """True when study 25 resolved a CAS number for the active or at least one source assessed it."""
    cas = ids.loc[ids["pesticide_key"] == key, "cas"]
    if len(cas) and not _blank(cas.iloc[0]):
        return True
    column = "active_key" if "active_key" in hazard.columns else "pesticide_key"
    n = hazard.loc[hazard[column] == key, "n_sources_assessed"]
    return bool(len(n) and n.iloc[0] > 0)
