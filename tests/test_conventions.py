import csv
import re
from pathlib import Path

import pandas as pd
import pytest

from hhp.conventions import convention_hits, convention_hits_detail

ROOT = Path(__file__).resolve().parents[1]
LISTS = pd.DataFrame([
    ("stockholm", "Annex A", "Aldrin", "309-00-2", "chemical", "stockholm_annexes", ""),
    ("stockholm", "Annex B", "DDT", "50-29-3", "chemical", "stockholm_annexes", ""),
    ("stockholm", "Annex C", "Dioxin", "1746-01-6", "chemical", "stockholm_annexes", ""),
    ("rotterdam", "Annex III", "Fenthion (ultra-low-volume formulations)", "55-38-9", "formulation",
     "rotterdam_annex3", ""),
    ("montreal", "Annex E Group I", "Methyl bromide", "74-83-9", "chemical", "montreal_controlled", ""),
], columns=["convention", "annex", "substance", "cas", "entry_type", "source_id", "locator"])
IDS = pd.DataFrame({"pesticide_key": ["aldrin", "ddt", "fenthion", "methyl bromide", "dioxin", "plain", "bromomethane"],
                    "cas": ["309-00-2", "50-29-3", "55-38-9", "", "1746-01-6", "999-99-9", ""]})


def test_stockholm_a_and_b_meet_c5_but_annex_c_does_not():
    assert convention_hits("aldrin", LISTS, IDS)["c5"] == "met"
    assert convention_hits("ddt", LISTS, IDS)["c5"] == "met"
    assert convention_hits("dioxin", LISTS, IDS)["c5"] == "not_met_on_source"


def test_montreal_found_by_name_when_no_cas():
    assert convention_hits("methyl bromide", LISTS, IDS)["c7"] == "met"


def test_cas_match_beats_a_different_spelling():
    ids = pd.DataFrame({"pesticide_key": ["aldrin tech"], "cas": ["309-00-2"]})
    assert convention_hits("aldrin tech", LISTS, ids)["c5"] == "met"


def test_rotterdam_formulation_entry_is_its_own_state_and_is_flagged():
    assert convention_hits("fenthion", LISTS, IDS)["c6"] == "met_formulation_only"
    detail = convention_hits_detail("fenthion", LISTS, IDS)
    assert detail[0]["formulation_only"] is True and detail[0]["convention"] == "rotterdam"


def test_unknown_active_is_not_met_everywhere_never_an_error():
    assert convention_hits("nobody", LISTS, IDS) == {"c5": "not_met_on_source", "c6": "not_met_on_source",
                                                    "c7": "not_met_on_source"}


REAL = pd.read_csv(ROOT / "data" / "convention_lists.csv", dtype=str, keep_default_na=False)
REGISTER = {r["source_id"]: r for r in csv.DictReader(open(ROOT / "data" / "source_register.csv", encoding="utf-8"))}


def test_every_real_row_names_a_registered_source_and_locator():
    assert (REAL["source_id"].isin(REGISTER)).all() and (REAL["locator"] != "").all()
    assert set(REAL["convention"]) == {"stockholm", "rotterdam", "montreal"}


def _words(text):
    return re.sub(r"\s+", " ", text.lower())


@pytest.mark.parametrize("row", REAL.to_dict("records"), ids=lambda r: f"{r['convention']}:{r['substance'][:30]}")
def test_every_row_is_in_its_archived_document(row):
    path = ROOT / REGISTER[row["source_id"]]["file"]
    if not path.exists():
        pytest.skip("raw source not on this machine")
    if path.suffix == ".pdf":
        import fitz
        text = _words(" ".join(p.get_text() for p in fitz.open(path)))
    else:
        text = _words(re.sub(r"<[^>]+>", " ", path.read_text(encoding="utf-8", errors="ignore")))
    if row["convention"] == "montreal":
        assert row["cas"] and "ch3br" in text and "methyl bromide" in text
    elif row["convention"] == "stockholm":
        assert _words(row["substance"].split(" (")[0]) in text
    elif row["cas"]:
        assert row["cas"] in text
    else:
        assert _words(row["substance"][:30]) in text


def test_alias_table_finds_isonames_and_group_entries():
    lists = pd.read_csv(ROOT / "data" / "convention_lists.csv", dtype=str, keep_default_na=False)
    ids = pd.read_csv(ROOT / "data" / "study25" / "pesticide_ids.csv")
    assert convention_hits("endosulfan", lists, ids)["c5"] == "met"
    assert convention_hits("camphechlor", lists, ids)["c5"] == "met"
    assert convention_hits("camphechlor", lists, ids)["c6"] == "met"
    assert convention_hits("ethylene dibromide", lists, ids)["c6"] == "met"
    assert convention_hits("phenylmercury acetate", lists, ids)["c6"] == "met"
    assert convention_hits("parathion-methyl", lists, ids)["c6"] == "met_formulation_only"
    assert convention_hits("chlorothalonil", lists, ids)["c5"] == "not_met_on_source"


def test_every_alias_points_at_a_real_list_row():
    al = pd.read_csv(ROOT / "data" / "convention_aliases.csv")
    rows = set(zip(REAL["convention"], REAL["substance"]))
    assert all((c, sub) in rows for c, sub in zip(al["convention"], al["substance"]))


def test_tributyltin_entry_is_listed():
    assert REAL["substance"].str.contains("tributyltin", case=False).any()
