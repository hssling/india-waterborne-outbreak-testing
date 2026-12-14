"""DEV-4 (post hoc, prompted by the pre-registered author check): author-adjudicator differences, the frozen rules
rescored against the author-corrected reference, and Q3 under the author's stricter reading of `culture`.
The primary coding (v0.1.0 + DEV-2) is unchanged."""
import importlib.util
from pathlib import Path

import pandas as pd

from wot.authorcheck import author_reference
from wot.coding import code_outbreaks
from wot.validate import score

ROOT = Path(__file__).resolve().parents[1]
D, O = ROOT / "data", ROOT / "outputs"
spec = importlib.util.spec_from_file_location("analysis10", ROOT / "src" / "10_analysis.py")
a10 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a10)


def _csv(p):
    return pd.read_csv(p, dtype=str, keep_default_na=False)


def main():
    marks, corr = _csv(D / "author_check_marks.csv"), _csv(D / "author_check_corrections.csv")
    reading = _csv(D / "author_reading_test_method.csv")
    ref = _csv(D / "validation_reference.csv")
    new = author_reference(ref, corr, reading)
    new.to_csv(D / "validation_reference_author.csv", index=False)
    rule = _csv(D / "validation_rule_answers_v0.1.0.csv")
    score(rule, new).to_csv(O / "author_check_accuracy.csv", index=False)

    summ = [("entries_checked", len(marks)), ("agreed", int((marks.agree == "Y").sum())),
            ("differed", int((marks.agree == "N").sum()))]
    summ += [(f"differed_{f}", int((corr.field == f).sum())) for f in sorted(corr.field.unique())]
    summ += [("reference_culture_adjudicated", len(reading)),
             ("reference_culture_author", int((reading.author_reading == "culture").sum())),
             ("reference_rows_changed", int((ref.set_index("id") != new.set_index("id")).any(axis=1).sum()))]
    pd.DataFrame(summ, columns=["item", "value"]).to_csv(O / "author_check_summary.csv", index=False)

    tf = pd.read_csv(O / "outbreaks_tablefields.csv")
    notes = pd.read_parquet(ROOT / "data_local" / "notes_study.parquet")
    st = code_outbreaks(tf, notes, strict_culture=True)
    frozen = pd.read_csv(O / "outbreaks_coded.csv")
    assert (st.id.values == frozen.id.values).all()
    s = st[(st.disease_class == "waterborne") & (st.water_sampled == "yes")]
    q = [a10.prop("q3_method_named", (s.test_method != "not_stated").sum(), len(s))]
    for m in ("culture", "h2s", "mpn", "other", "not_stated"):
        q.append(a10.prop(f"q3_method_{m}", (s.test_method == m).sum(), len(s)))
    pd.DataFrame(q).to_csv(O / "q3_strict_sensitivity.csv", index=False)
    changed = int((st.test_method.astype(str).values != frozen.test_method.astype(str).values).sum())
    print(dict(summ), "| strict reading changes test_method in", changed, "of", len(st), "outbreaks")


if __name__ == "__main__":
    main()
