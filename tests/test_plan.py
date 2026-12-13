from pathlib import Path

from wot.fields import VOCAB, COUNTS, INDICATORS

PLAN = (Path(__file__).resolve().parents[1] / "docs" / "ANALYSIS_PLAN.md").read_text(encoding="utf-8")


def test_plan_names_outputs_fields_and_vocabularies():
    for item in ("Table 1", "Table 2", "Table 3", "Fig. 1", "Fig. 2", "Supplementary"):
        assert item in PLAN, item
    for f, vals in VOCAB.items():
        assert f in PLAN, f
        for v in vals:
            assert f"`{v}`" in PLAN, v
    for f in COUNTS + INDICATORS:
        assert f in PLAN, f


def test_plan_fixes_rules_seeds_and_thresholds():
    for rule in ("combine rule", "most informative", "ID year", "2026 reports", "food poisoning", "comparator",
                 "hepatitis B", "3617", "3622", "3623", "0.90", "0.80", "fresh random sample of 100",
                 "descriptive only", "stops for the author", "GEE", "exchangeable", "lme4", "fewer than 10",
                 "Wilson", "never coded as", "multi_district", "State column"):
        assert rule in PLAN, rule


def test_plan_reports_coverage_and_development_accuracy():
    for v in ("2023", "15", "51", "52", "HTTPError", "0.988", "250"):
        assert v in PLAN, v


def test_plan_discloses_what_had_been_seen():
    seen = PLAN.split("## What had been seen before registration")[1].split("\n## ")[0]
    for v in ("2022 week 30", "2023 week 30", "2024 week 20", "2025 week 30", "98", "55", "51",
              "421", "670", "1,484", "991", "3,566", "1,095", "3,450", "8,111", "22 of 205",
              "PMID 42681612", "PMID 42609998", "never run"):
        assert v in seen, v
