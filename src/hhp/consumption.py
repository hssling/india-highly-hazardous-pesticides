"""Share of chemical-pesticide consumption (product tonnage) in rows naming a highly hazardous active (spec 6.2).

Lower bound: rows naming one active that is an HHP. Upper bound: every row naming an HHP, mixtures at full weight.
Bio-pesticide rows are excluded. A cell that is not reported adds no zero. Product tonnage only.
"""
from pathlib import Path

import pandas as pd

from hhp.status import active_key

OVR = pd.DataFrame(columns=["name_raw", "active_key", "reason"])
OVERRIDE_FILE = Path(__file__).resolve().parents[2] / "data" / "dppqs_name_overrides.csv"


def load_overrides():
    """Curated spellings of DPPQS names (data/dppqs_name_overrides.csv)."""
    return pd.read_csv(OVERRIDE_FILE)
HEADLINE_YEARS = ["2021-22", "2022-23", "2023-24", "2024-25"]


def _parts(name):
    return [p.strip() for p in str(name).split("+") if p.strip()]


def share(table, hhp_keys, synonyms, overrides=None):
    """One row per year: lower_t, upper_t, total_chemical_t, lower_pct, upper_pct, rows_not_reported, unmatched_t."""
    overrides = load_overrides() if overrides is None else overrides
    chem = table[table["section"] == "chemical"]
    keys = {name: [active_key(p, synonyms, overrides) for p in _parts(name)] for name in chem["name"].unique()}
    out = []
    for year, rows in chem.groupby("year"):
        rep = rows[rows["reported"]]
        lower = upper = unmatched = 0.0
        for name, value in zip(rep["name"], rep["value"]):
            parts = keys[name]
            if any(k in hhp_keys for k in parts if k):
                upper += value
                if len(parts) == 1:
                    lower += value
            if any(k is None for k in parts):
                unmatched += value
        total = float(rep["value"].sum())
        out.append({"year": year, "lower_t": lower, "upper_t": upper, "total_chemical_t": total,
                    "lower_pct": 100 * lower / total if total else float("nan"),
                    "upper_pct": 100 * upper / total if total else float("nan"),
                    "rows_not_reported": int((~rows["reported"]).sum()), "unmatched_t": unmatched,
                    "provisional": bool(rows["provisional"].any())})
    return pd.DataFrame(out)


def headline(df):
    """The 2021-22 to 2024-25 rows; 2025-26 (provisional) is shown apart."""
    return df[df["year"].isin(HEADLINE_YEARS) & ~df["provisional"]].reset_index(drop=True)


def share_sets(table, sets, synonyms, overrides=None):
    """`share` for several named sets of active keys; one row per set and year, with a `set` column."""
    parts = []
    for name, keys in sets.items():
        df = share(table, keys, synonyms, overrides)
        df.insert(0, "set", name)
        parts.append(df)
    return pd.concat(parts, ignore_index=True)


def by_year(group):
    """Tonnage per year from rows of one name, summing duplicate source rows of the same name."""
    return {y: float(v) for y, v in group.groupby("year")["value"].sum().items()}
