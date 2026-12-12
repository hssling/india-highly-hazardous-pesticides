import pandas as pd

from hhp.pan import compare

COUNTS = pd.DataFrame([(2022, "pan_india_counts", 120, 318, "PAN criteria", "p1")],
                      columns=["year", "source_id", "n_hazardous", "n_total", "definition", "locator"])


def test_names_mode_returns_the_three_sets():
    r = compare({"a", "b"}, {"b", "c"}, COUNTS)
    assert r["mode"] == "names" and r["both"] == {"b"} and r["ours_only"] == {"a"} and r["pan_only"] == {"c"}


def test_counts_mode_never_returns_name_sets():
    r = compare({"a", "b"}, None, COUNTS)
    assert r["mode"] == "counts" and not {"both", "ours_only", "pan_only"} & set(r)
    assert r["pan_counts"][0]["n_hazardous"] == 120


def test_definition_note_always_present():
    assert "different definitions" in compare({"a"}, {"a"}, COUNTS)["definition_note"]
    assert "different definitions" in compare({"a"}, None, COUNTS)["definition_note"]
