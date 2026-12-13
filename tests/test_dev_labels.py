from pathlib import Path

import pandas as pd
import pytest

from wot.fields import VOCAB, COUNTS, INDICATORS, ALL_FIELDS

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "data" / "dev_labels.csv"
IDS = ROOT / "data" / "dev_sample_ids.csv"

pytestmark = pytest.mark.skipif(not LAB.exists(), reason="development labels not written yet")


def labels():
    return pd.read_csv(LAB, dtype=str, keep_default_na=False)


def test_250_unique_dev_years_waterborne():
    L, S = labels(), pd.read_csv(IDS, dtype=str)
    assert len(L) == 250 and L["key"].is_unique
    assert set(L["key"]) == set(S["key"])
    assert S["id_year"].astype(int).between(2017, 2021).all()
    assert (S["disease_class"] == "waterborne").all()


def test_values_in_vocabularies():
    L = labels()
    for f, v in VOCAB.items():
        assert set(L[f]) <= v, f
    for f in INDICATORS:
        assert set(L[f]) <= {"0", "1"}, f
    for f in COUNTS:
        assert L[f].map(lambda x: x == "" or x.isdigit()).all(), f
    assert set(ALL_FIELDS) <= set(L.columns)


def test_internal_consistency():
    L = labels()
    both = (L.n_water_samples != "") & (L.n_unsatisfactory != "")
    assert (L[both].n_unsatisfactory.astype(int) <= L[both].n_water_samples.astype(int)).all()
    assert ((L.water_result == "not_applicable") == (L.water_sampled != "yes")).all()
    assert ((L.test_method == "not_applicable") == (L.water_sampled != "yes")).all()
    assert ((L.water_lab_type == "not_applicable") == (L.water_sampled != "yes")).all()
