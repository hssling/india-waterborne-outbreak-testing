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


def gee_sampling(df, ref="diarrhoeal", year_categorical=False):
    """Logistic GEE of water sampling, exchangeable correlation clustered by State (all resolved States are clusters;
    pooling is for display only). Complete cases on cases and deaths; falls back to an independence working
    correlation (robust errors) if the exchangeable fit fails, recorded in attrs."""
    import statsmodels.api as sm
    import statsmodels.formula.api as smf
    d = df.copy()
    d["cases_n"] = pd.to_numeric(d.cases, errors="coerce")
    d["deaths_n"] = pd.to_numeric(d.deaths, errors="coerce")
    keep = d.cases_n.notna() & d.deaths_n.notna()
    n_excl = int((~keep).sum())
    d = d[keep].copy()
    d["y"] = (d.water_sampled == "yes").astype(int)
    d["log_cases"] = np.log(d.cases_n + 1)
    d["any_death"] = (d.deaths_n > 0).astype(int)
    d["id_year"] = d.id_year.astype(int) - (0 if year_categorical else 2022)
    yr = "C(id_year)" if year_categorical else "id_year"
    f = f"y ~ C(disease_group, Treatment(reference='{ref}')) + {yr} + log_cases + any_death"
    structure = "exchangeable"
    try:
        m = smf.gee(f, groups="state", data=d, family=sm.families.Binomial(),
                    cov_struct=sm.cov_struct.Exchangeable()).fit()
        if not np.all(np.isfinite(m.params)):
            raise ValueError("non-finite estimates")
    except Exception:
        structure = "independence"
        m = smf.gee(f, groups="state", data=d, family=sm.families.Binomial(),
                    cov_struct=sm.cov_struct.Independence()).fit()
    ci = m.conf_int()
    out = pd.DataFrame({"term": m.params.index, "or": np.exp(m.params.values),
                        "lo": np.exp(ci[0].values), "hi": np.exp(ci[1].values), "p": m.pvalues.values})
    out.attrs.update(n_used=len(d), n_excluded=n_excl, structure=structure, n_clusters=int(d.state.nunique()))
    return out


def delay_summary(df, by):
    rows = []
    for key, g in df.groupby(by, dropna=False):
        x = pd.to_numeric(g.delay_days, errors="coerce")
        v = x.dropna()
        rows.append({**dict(zip(by, key if isinstance(key, tuple) else (key,))), "n": len(v), "n_missing": int(x.isna().sum()),
                     "median": v.median() if len(v) else np.nan, "q1": v.quantile(.25) if len(v) else np.nan,
                     "q3": v.quantile(.75) if len(v) else np.nan})
    return pd.DataFrame(rows)


def mh_stratified(df, stratum, exposure, outcome):
    """Mantel-Haenszel pooled odds ratio of a binary outcome by a binary exposure across strata, with its 95% CI and
    the Cochran-Mantel-Haenszel test P (statsmodels StratifiedTable). Strata lacking either exposure level are dropped."""
    from statsmodels.stats.contingency_tables import StratifiedTable
    tabs = []
    for _, g in df.groupby(stratum):
        t = pd.crosstab(g[exposure], g[outcome]).reindex(index=[1, 0], columns=[1, 0], fill_value=0)
        if t.loc[1].sum() and t.loc[0].sum():
            tabs.append(t.values.astype(float))
    st = StratifiedTable(tabs)
    lo, hi = st.oddsratio_pooled_confint()
    return {"or": st.oddsratio_pooled, "lo": lo, "hi": hi, "p": st.test_null_odds().pvalue, "n_strata": len(tabs)}
