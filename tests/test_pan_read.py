from pathlib import Path

import fitz
import pandas as pd
import pytest

from hhp.pan_read import pan_keys, read_pan_names

ROOT = Path(__file__).resolve().parents[1]


def _pdf(tmp_path):
    doc = fitz.open()
    page = doc.new_page()
    lines = ["PAN International List of Highly Hazardous Pesticides / table of active ingredients - December 2024",
             "CAS number", "Pesticide", "WHO Ia", "1", "309-00-2", "Aldrin", "3", "2", "1071-83-6",
             "Glyphosate", "(grouped)", "3", "77-77-7", "Paraquat dichloride", "4", "-", "Unknown stuff"]
    page.insert_text((40, 40), "\n".join(lines[:1]))
    y = 60
    for line in lines[1:]:
        page.insert_text((40, y), line)
        y += 14
        if y > 780:
            break
    path = tmp_path / "pan.pdf"
    doc.save(path)
    return path


def test_names_read_in_order_with_cas_and_row_number(tmp_path):
    rows = read_pan_names(_pdf(tmp_path))
    assert [r["name"] for r in rows][:3] == ["Aldrin", "Glyphosate", "Paraquat dichloride"]
    assert rows[0]["cas"] == "309-00-2" and rows[0]["row"] == 1 and rows[1]["row"] == 2


def test_header_lines_are_not_names(tmp_path):
    names = [r["name"] for r in read_pan_names(_pdf(tmp_path))]
    assert "Pesticide" not in names and "CAS number" not in names


def test_keys_match_by_synonym_and_report_unmatched():
    syn = pd.DataFrame([("Aldrin", "aldrin", "aldrin", "active", ""),
                        ("Paraquat dichloride", "paraquat dichloride", "paraquat", "active", "")],
                       columns=["name_raw", "iso_name", "parent_for_mrl", "kind", "source"])
    uni = pd.DataFrame({"active_key": ["aldrin", "paraquat dichloride", "other"]})
    aliases = pd.DataFrame([("Glyphosate", "glyphosate", "x")], columns=["pan_name", "active_key", "reason"])
    keys, unmatched = pan_keys(["Aldrin", "paraquat dichloride", "Glyphosate", "Unknown stuff"], uni, syn, aliases)
    assert keys == {"aldrin", "paraquat dichloride"} and unmatched == ["Glyphosate", "Unknown stuff"]


def test_real_list_numbering_is_nearly_complete():
    pdf = ROOT / "data_raw" / "pan_hhp_list_2024.pdf"
    if not pdf.exists():
        pytest.skip("raw source not on this machine")
    rows = read_pan_names(pdf)
    last = max(r["row"] for r in rows)
    assert last >= 350 and len({r["row"] for r in rows}) >= 0.95 * last


def test_exact_iso_names_and_separators_match():
    syn = pd.DataFrame([("Lindane (Gamma-HCH)", "lindane", "lindane", "active", "")],
                       columns=["name_raw", "iso_name", "parent_for_mrl", "kind", "source"])
    uni = pd.DataFrame({"active_key": ["lindane", "dichlorvos", "ethylene dibromide", "paraquat dichloride", "naled"]})
    al = pd.DataFrame(columns=["pan_name", "active_key", "reason"])
    names = ["Lindane", "Dichlorvos; DDVP", "Ethylene dibromide;", "Paraquat dichloride /", "Hydrogen cyanide**"]
    keys, unmatched = pan_keys(names, uni, syn, al)
    assert keys == {"lindane", "dichlorvos", "ethylene dibromide", "paraquat dichloride"}
    assert unmatched == ["Hydrogen cyanide**"]


def test_curated_pan_aliases_are_real_and_reasoned():
    al = pd.read_csv(ROOT / "data" / "pan_aliases.csv")
    uni = set(pd.read_csv(ROOT / "outputs" / "universe.csv")["active_key"])
    assert len(al) == 5 and set(al["active_key"]) <= uni and al["reason"].str.len().gt(5).all()
