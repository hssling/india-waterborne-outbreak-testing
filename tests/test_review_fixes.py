"""Outputs added after the accuracy review of the draft (DEV-3)."""
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
O = ROOT / "outputs"
pytestmark = pytest.mark.skipif(not (O / "table1.csv").exists(), reason="analysis not run yet")


def wb():
    c = pd.read_csv(O / "outbreaks_coded.csv")
    return c[c.disease_class == "waterborne"]


def test_water_result_confusion_matches_accuracy():
    m = pd.read_csv(O / "validation_confusion_water_result.csv", index_col=0)
    assert int(m.values.sum()) == 300
    acc = pd.read_csv(O / "validation_accuracy.csv").set_index("field").loc["water_result", "accuracy"]
    diag = sum(m.loc[k, k] for k in m.index if k in m.columns)
    assert diag / 300 == pytest.approx(acc)


def test_q4_stratified_by_disease_group():
    t = pd.read_csv(O / "q4_stratified.csv").set_index("stratum")
    p = wb()
    groups = t.drop(index="mantel_haenszel")
    assert set(groups.index) == set(p.disease_group)
    assert int(groups.n.sum()) == len(p)
    mh = t.loc["mantel_haenszel"]
    assert mh["lo"] < mh["or"] < mh["hi"]


def test_gee_year_categorical_output_and_clusters():
    g = pd.read_csv(O / "gee_year_categorical.csv")
    assert sum("id_year" in t for t in g.term) == 3
    assert int(pd.read_csv(O / "gee.csv").n_clusters.iloc[0]) == wb().state.nunique()


def test_state_table_sensitivity_excludes_mismatches():
    s = pd.read_csv(O / "table3_sensitivity.csv")
    mm = pd.read_csv(O / "state_prefix_mismatch.csv").id
    p = wb()
    assert int(s.n.sum()) == int((~p.id.isin(mm)).sum())


def test_disease_group_composition():
    t = pd.read_csv(O / "disease_group_names.csv")
    p = wb()
    assert int(t.n.sum()) == len(p)
    assert set(t.disease_group) == set(p.disease_group)
