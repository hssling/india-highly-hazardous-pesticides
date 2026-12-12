import openpyxl
import pandas as pd

from hhp.consumption import headline, share
from hhp.dppqs import read_table

SYN = pd.DataFrame([(n, n.lower(), n.lower(), "active", "") for n in ("Alpha", "Beta", "Gamma", "Delta")],
                   columns=["name_raw", "iso_name", "parent_for_mrl", "kind", "source"])
HHP = {"alpha"}


def _book(tmp_path):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append([None] * 3)
    ws.append(["PESTICIDEWISE CONSUMPTION"])
    ws.append(["Unit : M.T."])
    ws.append(["S. No.", "Pesticides", "Group", "2021-22", "2022-23", "2023-24", "2024-25", "2025-26*"])
    ws.append([None, "CHEMICAL PESTICIDES"])
    ws.append([1, "Alpha", "i", 10, "NR", 12, 14, 20])
    ws.append([2, "Alpha + Beta", "i", 5, 5, None, 6, 7])
    ws.append([3, "Beta", "f", 100, 100, 100, 100, 100])
    ws.append([4, "Mystery", "f", 1, 1, 1, 1, 1])
    ws.append([None, "Total Chemical pesticides", None, 116, 106, 112, 121, 128])
    ws.append([5, "Alpha bioformulation", "bp", 1000, 1000, 1000, 1000, 1000])
    ws.append([None, "Total Bio Pesticides", None, 1000, 1000, 1000, 1000, 1000])
    path = tmp_path / "t.xlsx"
    wb.save(path)
    return path


def _share(tmp_path):
    return share(read_table(_book(tmp_path)), HHP, SYN).set_index("year")


def test_reader_marks_sections_blank_and_text_and_provisional(tmp_path):
    t = read_table(_book(tmp_path))
    assert set(t.loc[t["name"] == "Alpha bioformulation", "section"]) == {"bio"}
    assert set(t.loc[t["name"] == "Alpha", "section"]) == {"chemical"}
    alpha = t[t["name"] == "Alpha"].set_index("year")
    assert alpha.loc["2022-23", "reported"] == False and alpha.loc["2025-26", "provisional"] == True  # noqa: E712


def test_single_row_counts_in_lower_and_upper_mixture_in_upper_only_at_full_weight(tmp_path):
    s = _share(tmp_path)
    assert s.loc["2021-22", "lower_t"] == 10 and s.loc["2021-22", "upper_t"] == 15


def test_bio_rows_are_excluded_from_numerator_and_denominator(tmp_path):
    s = _share(tmp_path)
    assert s.loc["2021-22", "total_chemical_t"] == 116  # 10 + 5 + 100 + 1, no bio
    assert round(s.loc["2021-22", "upper_pct"], 2) == round(100 * 15 / 116, 2)


def test_blank_or_text_cell_adds_no_zero_and_is_counted(tmp_path):
    s = _share(tmp_path)
    assert s.loc["2022-23", "lower_t"] == 0 and s.loc["2022-23", "rows_not_reported"] == 1
    assert s.loc["2023-24", "upper_t"] == 12 and s.loc["2023-24", "rows_not_reported"] == 1


def test_unmatched_name_tonnage_is_reported(tmp_path):
    assert _share(tmp_path).loc["2021-22", "unmatched_t"] == 1


def test_2025_26_is_provisional_and_outside_the_headline(tmp_path):
    s = share(read_table(_book(tmp_path)), HHP, SYN)
    assert s.set_index("year").loc["2025-26", "provisional"] == True  # noqa: E712
    assert list(headline(s)["year"]) == ["2021-22", "2022-23", "2023-24", "2024-25"]
