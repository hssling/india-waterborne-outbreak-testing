from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
O = ROOT / "outputs"
pytestmark = pytest.mark.skipif(not (O / "table1.csv").exists(), reason="analysis not run yet")


def coded():
    return pd.read_csv(O / "outbreaks_coded.csv")


def test_table1_totals_match_classes():
    t1, c = pd.read_csv(O / "table1.csv"), coded()
    for cls in ("waterborne", "food_poisoning"):
        assert t1[t1.disease_class == cls].n.sum() == (c.disease_class == cls).sum()


def test_q1_share_and_q2_denominators():
    q, c = pd.read_csv(O / "q2_q4.csv").set_index("measure"), coded()
    p = c[c.disease_class == "waterborne"]
    assert q.loc["q1_sampled", "k"] == (p.water_sampled == "yes").sum() and q.loc["q1_sampled", "n"] == len(p)
    s = p[p.water_sampled == "yes"]
    withres = s.water_result.isin(["any_unsatisfactory", "all_satisfactory"])
    assert q.loc["q2_any_unsat_of_resulted", "n"] == withres.sum()
    both = s.n_water_samples.notna() & s.n_unsatisfactory.notna()
    assert q.loc["q2_pooled_sample_share", "n"] == s[both].n_water_samples.sum()
    assert q.loc["q2_pooled_sample_share", "k"] == s[both].n_unsatisfactory.sum()


def test_single_pooling_source_used_everywhere():
    pool = pd.read_csv(O / "display_pooling.csv").set_index("state").display_state
    t3 = pd.read_csv(O / "table3.csv")
    assert set(t3.display_state) == set(pool.values)
    d = pd.read_csv(O / "delay.csv")
    assert set(d[d.dimension == "state"].level) <= set(pool.values)


def test_delay_exclusions_and_late_blank():
    c = coded()
    p = c[c.disease_class == "waterborne"]
    ex = pd.read_csv(O / "delay_excluded.csv")
    assert ((ex.delay_days < 0) | (ex.delay_days > 365)).all()
    d = pd.read_csv(O / "delay.csv")
    allrow = d[(d.dimension == "all")].iloc[0]
    ok = p.delay_days.between(0, 365)
    assert allrow.n == ok.sum()
    assert p[p.section_first != "current"].delay_days.isna().all()


def test_gee_outputs_carry_metadata():
    for f in ("gee.csv", "gee_sensitivity.csv"):
        g = pd.read_csv(O / f)
        assert {"term", "or", "lo", "hi", "p", "n_used", "n_excluded", "structure"} <= set(g.columns)
    a, b = pd.read_csv(O / "gee.csv"), pd.read_csv(O / "gee_sensitivity.csv")
    assert b.n_used.iloc[0] + b.n_excluded.iloc[0] < a.n_used.iloc[0] + a.n_excluded.iloc[0]
