"""DEV-4: the author's check of 60 of the 300 validation outbreaks and the stricter reading of `culture`."""
from pathlib import Path

import pandas as pd
import pytest

from wot.coder import code_note

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data"
O = ROOT / "outputs"


def _csv(p):
    return pd.read_csv(p, dtype=str, keep_default_na=False)


def test_marks_are_60_with_55_agreements():
    m = _csv(D / "author_check_marks.csv")
    ref = _csv(D / "validation_reference.csv")
    assert len(m) == 60 and m.id.is_unique and set(m.id) <= set(ref.id)
    assert (m.agree == "Y").sum() == 55 and (m.agree == "N").sum() == 5
    corr = _csv(D / "author_check_corrections.csv")
    assert set(corr.id) == set(m.id[m.agree == "N"])


def test_default_coding_keeps_the_frozen_culture_rule():
    assert code_note("Three water samples were sent to DPHL and showed presence of E.coli.")["test_method"] == "culture"


def test_strict_reading_needs_a_named_culture_isolation_or_growth():
    e = "Three water samples were sent to DPHL and showed presence of E.coli."
    assert code_note(e, strict_culture=True)["test_method"] == "not_stated"
    g = "Two water samples were sent to DPHL, both showed growth of E.coli."
    assert code_note(g, strict_culture=True)["test_method"] == "culture"
    h = "Three water samples were sent to DPHL, both were H2S positive."
    assert code_note(h, strict_culture=True)["test_method"] == "h2s"


def test_strict_reading_changes_only_test_method():
    note = ("Cases reported from a village. Five water samples were collected and 3 were positive for E.coli. "
            "Chlorination was done. Two stool samples were positive for Vibrio cholerae.")
    a, b = code_note(note), code_note(note, strict_culture=True)
    assert {k for k in a if a[k] != b[k]} == {"test_method"}


def test_author_reference_differs_from_adjudicated_only_where_recorded():
    from wot.authorcheck import author_reference
    ref = _csv(D / "validation_reference.csv")
    new = author_reference(ref, _csv(D / "author_check_corrections.csv"), _csv(D / "author_reading_test_method.csv"))
    a, b = ref.set_index("id"), new.set_index("id")
    changed = (a != b).sum()
    assert set(changed[changed > 0].index) == {"test_method", "n_unsatisfactory"}
    assert b.loc["OR/SON/2024/17/776", "n_unsatisfactory"] == "2"
    assert b.loc["MG/RIB/2024/28/1514", "test_method"] == "other"
    assert (b.test_method == "culture").sum() == 8


def test_author_reference_rejects_a_reading_that_contradicts_a_correction():
    from wot.authorcheck import author_reference
    ref = _csv(D / "validation_reference.csv")
    reading = _csv(D / "author_reading_test_method.csv")
    reading.loc[reading.id == "KL/ERN/2025/37/1702", "author_reading"] = "culture"
    with pytest.raises(ValueError):
        author_reference(ref, _csv(D / "author_check_corrections.csv"), reading)


def test_outputs_report_rescored_accuracy_and_strict_q3():
    acc = _csv(O / "author_check_accuracy.csv").set_index("field")
    assert round(float(acc.loc["test_method", "accuracy"]), 3) == 0.933
    assert acc.loc["test_method", "passes"] == "True"
    assert round(float(acc.loc["n_unsatisfactory", "accuracy"]), 3) == 0.897
    q3 = _csv(O / "q3_strict_sensitivity.csv").set_index("measure")
    assert q3.loc["q3_method_named", ["k", "n"]].tolist() == ["418", "2233"]
    assert q3.loc["q3_method_culture", "k"] == "128"
    s = _csv(O / "author_check_summary.csv").set_index("item")
    assert s.loc["entries_checked", "value"] == "60" and s.loc["agreed", "value"] == "55"
