import numpy as np
import pandas as pd
import pytest

from wot.analysis import wilson, share_table, pool_small_states, gee_sampling, delay_summary, POOLED


def test_wilson_bounds():
    lo, hi = wilson(0, 10)
    assert lo == 0 and hi == pytest.approx(0.2775, abs=1e-4)
    lo, hi = wilson(5, 10)
    assert lo == pytest.approx(0.2366, abs=1e-4) and hi == pytest.approx(0.7634, abs=1e-4)


def test_share_table():
    df = pd.DataFrame({"g": ["a", "a", "b"], "f": [1, 0, 1]})
    t = share_table(df, ["g"], "f").set_index("g")
    assert t.loc["a", "n"] == 2 and t.loc["a", "k"] == 1 and t.loc["a", "share"] == 0.5


def test_pool_small_states_threshold_10():
    df = pd.DataFrame({"state": ["A"] * 9 + ["B"] * 10})
    out = pool_small_states(df)
    assert set(out.state) == {POOLED, "B"}


def test_gee_recovers_year_effect():
    rng = np.random.default_rng(1)
    n = 4000
    df = pd.DataFrame({"state": rng.choice(list("ABCDEFGHIJ"), n), "id_year": rng.choice([2022, 2023, 2024, 2025], n),
                       "disease_group": rng.choice(["diarrhoeal", "hepatitis", "typhoid"], n),
                       "cases": rng.integers(5, 200, n), "deaths": rng.integers(0, 2, n)})
    u = dict(zip("ABCDEFGHIJ", rng.normal(0, 0.5, 10)))
    lp = -1 + 1.0 * (df.id_year - 2022) + df.state.map(u)
    df["water_sampled"] = np.where(rng.random(n) < 1 / (1 + np.exp(-lp)), "yes", "no_mention")
    res = gee_sampling(df).set_index("term")
    yr = [t for t in res.index if "id_year" in t]
    assert 2.0 <= res.loc[yr[0], "or"] <= 3.5


def test_delay_summary_counts_missing():
    df = pd.DataFrame({"g": ["a"] * 4, "delay_days": [1, 3, None, 5]})
    r = delay_summary(df, ["g"]).iloc[0]
    assert r["median"] == 3 and r["n"] == 3 and r["n_missing"] == 1


def test_gee_complete_case_and_reference_group():
    rng = np.random.default_rng(2)
    n = 1500
    df = pd.DataFrame({"state": rng.choice(list("ABCDEFGHIJ"), n), "id_year": rng.choice([2022, 2023, 2024, 2025], n),
                       "disease_group": rng.choice(["diarrhoeal", "hepatitis", "cholera"], n),
                       "cases": rng.integers(5, 200, n).astype(float), "deaths": rng.integers(0, 2, n).astype(float),
                       "water_sampled": rng.choice(["yes", "no_mention"], n)})
    df.loc[:9, "cases"] = np.nan
    df.loc[10:14, "deaths"] = np.nan
    res = gee_sampling(df)
    assert res.attrs["n_used"] == n - 15 and res.attrs["n_excluded"] == 15
    assert not any("T.diarrhoeal" in t for t in res.term) and any("T.hepatitis" in t for t in res.term)
