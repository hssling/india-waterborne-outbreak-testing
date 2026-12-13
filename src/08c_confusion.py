"""DEV-3 (after the accuracy review): confusion matrices of the frozen rule answers against the adjudicated reference
for the categorical fields of the 300 validation outbreaks. Rows = reference, columns = rule."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ["water_sampled", "water_result", "test_method", "water_lab_type", "clinical_confirmed"]


def main():
    ref = pd.read_csv(ROOT / "data/validation_reference.csv", dtype=str, keep_default_na=False).set_index("id")
    rul = pd.read_csv(ROOT / "data/validation_rule_answers_v0.1.0.csv", dtype=str, keep_default_na=False).set_index("id")
    rul = rul.loc[ref.index]
    for f in FIELDS:
        m = pd.crosstab(ref[f].rename("reference"), rul[f].rename("rule"))
        lv = sorted(set(m.index) | set(m.columns))
        m = m.reindex(index=lv, columns=lv, fill_value=0)
        m.to_csv(ROOT / f"outputs/validation_confusion_{f}.csv")
        print(f, "\\n", m.to_string())


if __name__ == "__main__":
    main()
