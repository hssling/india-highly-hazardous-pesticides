import pandas as pd

from hhp.match import hazard_table, match_actives
from hhp.readers import SourceRecord

WHO = [SourceRecord("Newtox", ("111-11-8",), "PDF p. 1", {"who_class": "Ib"}),
       SourceRecord("Mildox", ("222-22-2",), "PDF p. 2", {"who_class": "III"})]
ECHA = [SourceRecord("newtox", ("111-11-8",), "ATP23 row 1", {"clp_carc": "1B"}),
        SourceRecord("Spelled Differently (ISO)", ("333-33-0",), "ATP23 row 9", {"clp_repr": "2"})]
SOURCES = {"who_hazard_2019": WHO, "echa_annex_vi": ECHA}
IDS = pd.DataFrame({"pesticide_key": ["old"], "cas": ["999-99-9"]})
CURATED = pd.DataFrame([("spellingvariant", "echa_annex_vi", "Spelled Differently (ISO)", "spelling")],
                       columns=["active_key", "source_id", "source_name", "reason"])
OLD = pd.DataFrame({"pesticide_key": ["old"], "clp_carc": [""], "clp_muta": [""], "clp_repr": [""],
                    "who_class": ["II"], "n_sources_assessed": [3]})
UNIVERSE = pd.DataFrame({"active_key": ["old", "newtox", "mildox", "spellingvariant", "ghost"]})


def _m():
    return match_actives(["newtox", "mildox", "spellingvariant", "ghost"], IDS, CURATED, SOURCES)


def test_exact_name_resolves_and_carries_values():
    m = _m().set_index(["active_key", "source_id"])
    assert m.loc[("newtox", "who_hazard_2019"), "status"] == "resolved"
    assert m.loc[("newtox", "echa_annex_vi"), "values"]["clp_carc"] == "1B"


def test_curated_row_resolves_a_spelling_difference_and_keeps_its_reason():
    m = _m().set_index(["active_key", "source_id"])
    assert m.loc[("spellingvariant", "echa_annex_vi"), "status"] == "curated"
    assert m.loc[("spellingvariant", "echa_annex_vi"), "locator"] == "ATP23 row 9"


def test_unmatched_active_is_unmatched_and_gets_no_category():
    m = _m().set_index(["active_key", "source_id"])
    assert m.loc[("ghost", "who_hazard_2019"), "status"] == "unmatched"
    row = hazard_table(UNIVERSE, OLD, _m()).set_index("active_key").loc["ghost"]
    assert pd.isna(row["who_class"]) and row["clp_carc"] == "" and row["n_sources_assessed"] == 0


def test_study25_rows_are_not_rematched_and_stay_unchanged():
    t = hazard_table(UNIVERSE, OLD, _m()).set_index("active_key")
    assert t.loc["old", "who_class"] == "II" and t.loc["old", "n_sources_assessed"] == 3
    assert t.loc["old", "origin"] == "study25" and t.loc["newtox", "origin"] == "new"
    assert "old" not in set(_m()["active_key"])


def test_one_row_per_active_and_new_values_come_from_the_matches():
    t = hazard_table(UNIVERSE, OLD, _m())
    assert t["active_key"].is_unique and len(t) == 5
    t = t.set_index("active_key")
    assert t.loc["newtox", "who_class"] == "Ib" and t.loc["newtox", "clp_carc"] == "1B"
    assert t.loc["spellingvariant", "clp_repr"] == "2" and t.loc["mildox", "who_class"] == "III"


def test_salts_use_the_parent_study25_row():
    from hhp.match import study25_key_map
    syn = pd.DataFrame([("Gly NH4", "glyphosate-ammonium", "glyphosate", "active", ""),
                        ("Gly", "glyphosate", "glyphosate", "active", ""),
                        ("New", "newtox", "newtox", "active", "")],
                       columns=["name_raw", "iso_name", "parent_for_mrl", "kind", "source"])
    old = pd.DataFrame({"pesticide_key": ["glyphosate"], "clp_carc": [""], "clp_muta": [""], "clp_repr": [""],
                        "who_class": ["III"], "n_sources_assessed": [2]})
    uni = pd.DataFrame({"active_key": ["glyphosate", "glyphosate-ammonium", "newtox"]})
    km = study25_key_map(uni["active_key"], syn, set(old["pesticide_key"]))
    assert km == {"glyphosate": "glyphosate", "glyphosate-ammonium": "glyphosate"}
    t = hazard_table(uni, old, _m(), key_map=km).set_index("active_key")
    assert t.loc["glyphosate-ammonium", "who_class"] == "III" and t.loc["glyphosate-ammonium", "origin"] == "study25"
    assert t.loc["newtox", "origin"] == "new"


def test_identified_accepts_the_active_key_column():
    from hhp.criteria import identified
    ids = pd.DataFrame({"pesticide_key": ["a"], "cas": ["1-1-1"]})
    haz = pd.DataFrame({"active_key": ["a", "b"], "n_sources_assessed": [0, 2]})
    assert identified("a", ids, haz) and identified("b", ids, haz) and not identified("c", ids, haz)


def test_biological_products_are_listed_not_classified():
    from hhp.criteria import assess_hazard
    r = assess_hazard({"who_class": "Ib", "clp_carc": "1B"}, identified=True, kind="biological")
    assert set(r.values()) == {"not_classified"}


def test_real_salts_map_to_study25_parents():
    from pathlib import Path
    from hhp.match import study25_key_map
    d = Path(__file__).resolve().parents[1] / "data"
    syn = pd.read_csv(d / "study24" / "pesticide_synonyms.csv")
    keys = set(pd.read_csv(d / "study25" / "pesticide_hazard.csv")["pesticide_key"])
    km = study25_key_map(["paraquat dichloride", "glyphosate-ammonium", "glyphosate-potassium"], syn, keys)
    assert km == {"paraquat dichloride": "paraquat", "glyphosate-ammonium": "glyphosate",
                  "glyphosate-potassium": "glyphosate"}
