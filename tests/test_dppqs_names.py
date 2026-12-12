from pathlib import Path

import pandas as pd
import pytest

from hhp.consumption import _parts, load_overrides
from hhp.dppqs import read_table
from hhp.status import active_key

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data_raw" / "dppqs_pesticidewise_consumption_2021-26.xlsx"
SYN = pd.read_csv(ROOT / "data" / "study24" / "pesticide_synonyms.csv")
DECLARED = set(pd.read_csv(ROOT / "data" / "dppqs_declared_unresolved.csv")["name_raw"])


def test_override_targets_are_known_actives():
    known = set(SYN["iso_name"].dropna().str.lower())
    targets = set(load_overrides()["active_key"])
    assert targets <= known, sorted(targets - known)


def test_every_dppqs_name_part_resolves_or_is_declared():
    if not RAW.exists():
        pytest.skip("raw source not on this machine")
    table = read_table(RAW)
    ovr = load_overrides()
    parts = {p for n in table.loc[table["section"] == "chemical", "name"].unique() for p in _parts(n)}
    missing = sorted(p for p in parts if active_key(p, SYN, ovr) is None and p not in DECLARED)
    assert missing == []


def test_hhp_relevant_misspellings_now_resolve():
    ovr = load_overrides()
    assert active_key("Oxydemeton methyl", SYN, ovr) == "oxydemeton-methyl"
    assert active_key("Captafol/Difolaton", SYN, ovr) == "captafol"
    assert active_key("Diclorvos", SYN, ovr) == "dichlorvos"
