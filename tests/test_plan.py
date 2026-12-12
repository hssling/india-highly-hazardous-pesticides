from pathlib import Path

PLAN = (Path(__file__).resolve().parents[1] / "docs" / "ANALYSIS_PLAN.md").read_text(encoding="utf-8")


def test_plan_names_every_output_state_and_rule():
    for item in ("Table 1", "Table 2", "Fig. 1", "Fig. 2", "Supplementary Table S1", "PAN comparison"):
        assert item in PLAN, item
    for rule in ("met", "not met on this source", "not classified", "not matched", "Criterion 8 is not assessed",
                 "Annex A or B", "Annex D", "1A or 1B", "Class Ia or Ib", "registered_with_banned_formulation",
                 "refused", "restricted", "lower bound", "upper bound", "2021-22 to 2024-25", "provisional",
                 "bio-pesticide", "product tonnage", "names", "different definitions", "no model is used",
                 "never \"exposure\" or \"risk\""):
        assert rule in PLAN, rule


def test_plan_pins_source_versions():
    for v in ("ATP23", "WHO 2019", "2026-12-11", "1 November 2026", "Rotterdam Convention text", "2025",
              "Handbook for the Montreal Protocol", "December 2024", "v1.0.2", "v1.0.0"):
        assert v in PLAN, v


def test_plan_discloses_what_had_been_seen():
    seen = PLAN.split("## What had been seen before registration")[1].split("\n## ")[0]
    for value in ("226", "Ia", "1B", "443", "351", "23,331", "PAN India", "120", "study 29"):
        assert value in seen, value


def test_plan_states_the_review_fixes():
    for rule in ("met_formulation_only", "convention_aliases.csv", "dppqs_name_overrides.csv", "third band",
                 "parent_for_mrl", "366", "falls back to counts", "pages 31-35", "222 of them"):
        assert rule in PLAN, rule
    assert "single author" in PLAN
