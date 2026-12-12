import csv
from pathlib import Path

import pytest

from hhp.sources import sha256_file

ROOT = Path(__file__).resolve().parents[1]
ROWS = list(csv.DictReader(open(ROOT / "data" / "source_register.csv", encoding="utf-8")))


def _manifest(folder):
    return list(csv.DictReader(open(ROOT / "data" / folder / "MANIFEST.csv", encoding="utf-8")))


def test_copies_match_manifest():
    s24, s25 = _manifest("study24"), _manifest("study25")
    assert {r["file"] for r in s24} == {"registered_pesticides.csv", "banned_pesticides.csv", "pesticide_synonyms.csv",
                                  "census_pairs.csv"}
    assert {r["file"] for r in s25} == {"pesticide_hazard.csv", "pesticide_source_matches.csv", "pesticide_ids.csv"}
    assert {r["tag"] for r in s24} == {"v1.0.2"} and {r["tag"] for r in s25} == {"v1.0.0"}
    for folder, rows in (("study24", s24), ("study25", s25)):
        assert all(sha256_file(ROOT / "data" / folder / r["file"]) == r["sha256"] for r in rows)


def test_every_register_row_has_hash_and_date_or_is_unavailable():
    assert len({r["source_id"] for r in ROWS}) == len(ROWS)
    for r in ROWS:
        assert r["url"].startswith("https://"), r["source_id"]
        assert len(r["accessed"]) == 10, r["source_id"]
        if r["status"] == "archived":
            assert len(r["sha256"]) == 64, r["source_id"]
        else:
            assert r["status"] == "unavailable" and r["note"], r["source_id"]


def test_required_sources_are_registered():
    ids = {r["source_id"] for r in ROWS}
    assert {"echa_annex_vi", "who_hazard_2019", "eu_active_substances", "dppqs_use", "stockholm_annexes",
            "rotterdam_annex3", "montreal_controlled", "who_hhp_guidelines", "pan_hhp_list", "pan_india_counts"} <= ids


@pytest.mark.parametrize("row", ROWS, ids=lambda r: r["source_id"])
def test_registered_files_present_match_their_hash(row):
    path = ROOT / row["file"]
    if row["status"] != "archived" or not path.exists():
        pytest.skip("not archived or raw source not on this machine")
    assert sha256_file(path) == row["sha256"]
