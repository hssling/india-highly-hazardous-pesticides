from pathlib import Path

import pandas as pd
import pytest

from hhp.criteria import criterion1
from hhp.readers import SourceRecord
from hhp.sources_ext import clean_who_name, eu_cas_ids, with_alternatives, who_extra_records

ROOT = Path(__file__).resolve().parents[1]


def test_who_names_lose_footnote_digits_and_bracket_tags():
    assert clean_who_name("Aldrin1,2") == "Aldrin"
    assert clean_who_name("Ethylene dichloride1") == "Ethylene dichloride"
    assert clean_who_name("Paris green [C]") == "Paris green"
    assert clean_who_name("2,4,5-T") == "2,4,5-T"
    assert clean_who_name("1,3-Dichloropropene") == "1,3-Dichloropropene"


def test_fumigant_and_obsolete_classes_are_not_ia_ib():
    assert criterion1("FM") == "not_classified" and criterion1("O") == "not_met_on_source"


def test_echa_alternatives_are_split_on_semicolons_and_numbering():
    rec = SourceRecord("1,3-dichloropropene [1]\n(Z)-1,3-dichloropropene [2]", ("542-75-6",), "r", {})
    rec2 = SourceRecord("magnesium phosphide; trimagnesium diphosphide", (), "r2", {})
    out = with_alternatives([rec, rec2])
    assert "1,3-dichloropropene" in out[0].aliases and "(z)-1,3-dichloropropene" in {a.lower() for a in out[0].aliases}
    assert "magnesium phosphide" in out[1].aliases and out[1].locator == "r2" and out[1].values == {}


def test_eu_export_gives_cas_by_exact_name_only(tmp_path):
    f = tmp_path / "eu.jsonl"
    f.write_text('{"substance_name": "Pyrifluquinazon", "as_cas_number": "337458-27-2"}\n'
                 '{"substance_name": "Two CAS", "as_cas_number": "50-00-0, 109-86-4"}\n'
                 '{"substance_name": "No CAS", "as_cas_number": null}\n', encoding="utf-8")
    ids = eu_cas_ids(["pyrifluquinazon", "two cas", "no cas", "ghost"], f)
    assert ids.set_index("pesticide_key")["cas"].to_dict() == {"pyrifluquinazon": "337458-27-2"}


def test_real_who_tables_6_and_8():
    pdf = ROOT / "data_raw" / "who_hazard_2019.pdf"
    if not pdf.exists():
        pytest.skip("raw source not on this machine")
    rec = {r.name.lower(): r.values["who_class"] for r in who_extra_records(pdf)}
    assert rec["leptophos"] == "O" and rec["aldrin"] == "O"
    assert rec["1,3-dichloropropene"] == "FM" and rec["ethylene oxide"] == "FM"


def test_real_classification_after_dev4():
    f = ROOT / "outputs" / "classification.csv"
    if not f.exists():
        pytest.skip("run src/03_classify.py first")
    c = pd.read_csv(f, keep_default_na=False).set_index("active_key")
    assert c.loc["copper acetoarsenite", "c1"] == "met" and c.loc["copper acetoarsenite", "in_main_set"]  # WHO Ib "Paris green"
    assert c.loc["leptophos", "c1"] == "not_met_on_source"          # WHO Table 6, class O
    assert c.loc["1,3-dichloropropene", "c2"] == "not_met_on_source" and c.loc["magnesium phosphide", "c3"] == "not_met_on_source"
    assert c.loc["pyrifluquinazon", "c3"] == "not_met_on_source"    # CAS known from the EU export; no ECHA entry
    assert c.loc["dicrotophos", "c1"] == "met"
