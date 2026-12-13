"""Proportions, pooling, the GEE model of water sampling, and delay summaries."""
import math

import numpy as np
import pandas as pd

POOLED = "Pooled (fewer than 10 outbreaks)"


def wilson(k: int, n: int, z: float = 1.959963984540054):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, c - h), min(1.0, c + h))


def share_table(df, by, flag):
    g = df.groupby(by, dropna=False)[flag].agg(n="size", k="sum").reset_index()
    g["share"] = g.k / g.n
    ci = [wilson(int(k), int(n)) for k, n in zip(g.k, g.n)]
    g["lo"], g["hi"] = [c[0] for c in ci], [c[1] for c in ci]
    return g


def pool_small_states(df, min_n=10, col="state"):
    out = df.copy()
    counts = out[col].value_counts()
    out.loc[out[col].map(counts) < min_n, col] = POOLED
    return out


def gee_sampling(df):
    import statsmodels.api as sm
    import statsmodels.formula.api as smf
    d = df.copy()
    d["y"] = (d.water_sampled == "yes").astype(int)
    d["log_cases"] = np.log(pd.to_numeric(d.cases, errors="coerce").fillna(0) + 1)
    d["any_death"] = (pd.to_numeric(d.deaths, errors="coerce").fillna(0) > 0).astype(int)
    d["id_year"] = d.id_year.astype(int) - 2022
    m = smf.gee("y ~ C(disease_group) + id_year + log_cases + any_death", groups="state", data=d,
                family=sm.families.Binomial(), cov_struct=sm.cov_struct.Exchangeable()).fit()
    ci = m.conf_int()
    return pd.DataFrame({"term": m.params.index, "or": np.exp(m.params.values),
                         "lo": np.exp(ci[0].values), "hi": np.exp(ci[1].values), "p": m.pvalues.values})


def delay_summary(df, by):
    rows = []
    for key, g in df.groupby(by, dropna=False):
        x = pd.to_numeric(g.delay_days, errors="coerce")
        v = x.dropna()
        rows.append({**dict(zip(by, key if isinstance(key, tuple) else (key,))), "n": len(v), "n_missing": int(x.isna().sum()),
                     "median": v.median() if len(v) else np.nan, "q1": v.quantile(.25) if len(v) else np.nan,
                     "q3": v.quantile(.75) if len(v) else np.nan})
    return pd.DataFrame(rows)
