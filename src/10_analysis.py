"""Phase 2 Task 5: analysis tables per ANALYSIS_PLAN.md section 7 (Q1-Q6). No field failed validation twice, so all
fields are analysed."""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency

from wot.analysis import POOLED, delay_summary, gee_sampling, mh_stratified, wilson

ROOT = Path(__file__).resolve().parents[1]
O = ROOT / "outputs"
RESULTED = ["any_unsatisfactory", "all_satisfactory"]


def prop(measure, k, n, **extra):
    lo, hi = wilson(int(k), int(n))
    return {"measure": measure, "k": int(k), "n": int(n), "share": k / n if n else np.nan, "lo": lo, "hi": hi, **extra}


def chi_p(df, col, flag):
    t = pd.crosstab(df[col], df[flag])
    return chi2_contingency(t)[1] if t.shape[0] > 1 and t.shape[1] > 1 else np.nan


def case_band(c):
    c = pd.to_numeric(c, errors="coerce")
    return pd.cut(c, [-1, 9, 49, np.inf], labels=["under 10", "10-49", "50 or more"]).astype(str)


def main():
    c = pd.read_csv(O / "outbreaks_coded.csv")
    c["sampled"] = (c.water_sampled == "yes").astype(int)
    p = c[c.disease_class == "waterborne"].copy()
    s = p[p.sampled == 1].copy()

    # Table 1
    rows = []
    for (cls, y), g in c.groupby(["disease_class", "id_year"]):
        sec = g.section_first.value_counts()
        rows.append({"disease_class": cls, "id_year": y, "n": len(g),
                     "cases": int(pd.to_numeric(g.cases, errors="coerce").sum()),
                     "deaths": int(pd.to_numeric(g.deaths, errors="coerce").sum()),
                     **{f"section_{k}": int(sec.get(k, 0)) for k in ("current", "late", "follow_up")}})
    pd.DataFrame(rows).to_csv(O / "table1.csv", index=False)

    # Q1-Q4
    q = [prop("q1_sampled", p.sampled.sum(), len(p)),
         prop("q1_stated_not_done", (p.water_sampled == "stated_not_done").sum(), len(p)),
         prop("comparator_food_poisoning_sampled", c[c.disease_class == "food_poisoning"].sampled.sum(),
              (c.disease_class == "food_poisoning").sum())]
    res = s.water_result.isin(RESULTED)
    q += [prop("q2_any_unsat_of_resulted", (s.water_result == "any_unsatisfactory").sum(), res.sum()),
          prop("q2_any_unsat_of_sampled", (s.water_result == "any_unsatisfactory").sum(), len(s)),
          prop("q2_result_stated_of_sampled", res.sum(), len(s)),
          prop("q2_pending_of_sampled", (s.water_result == "pending").sum(), len(s)),
          prop("q2_no_result_of_sampled", (s.water_result == "no_result_stated").sum(), len(s))]
    both = s.n_water_samples.notna() & s.n_unsatisfactory.notna()
    q.append(prop("q2_pooled_sample_share", s[both].n_unsatisfactory.sum(), s[both].n_water_samples.sum(),
                  n_outbreaks=int(both.sum())))
    q.append(prop("q2_sample_count_stated_of_sampled", s.n_water_samples.notna().sum(), len(s)))
    q += [prop("q3_method_named", (s.test_method != "not_stated").sum(), len(s)),
          prop("q3_lab_named", (s.water_lab_type != "not_stated").sum(), len(s))]
    for m in sorted(s.test_method.unique()):
        q.append(prop(f"q3_method_{m}", (s.test_method == m).sum(), len(s)))
    for m in sorted(s.water_lab_type.unique()):
        q.append(prop(f"q3_lab_{m}", (s.water_lab_type == m).sum(), len(s)))
    p["confirmed"] = (p.clinical_confirmed == "positive").astype(int)
    q.append(prop("q4_confirmed_all", p.confirmed.sum(), len(p)))
    pq = chi_p(p, "sampled", "confirmed")
    for v, lab in ((1, "sampled"), (0, "not_sampled")):
        g = p[p.sampled == v]
        q.append(prop(f"q4_confirmed_{lab}", g.confirmed.sum(), len(g), chi2_p=pq))
    for st in ("tested_negative", "pending", "not_stated"):
        q.append(prop(f"q4_clinical_{st}", (p.clinical_confirmed == st).sum(), len(p)))
    for f in [x for x in p.columns if x.startswith(("src_", "act_"))]:
        q.append(prop(f"ind_{f}_of_sampled", s[f].sum(), len(s)))
        q.append(prop(f"ind_{f}_of_all", p[f].sum(), len(p)))
    pd.DataFrame(q).to_csv(O / "q2_q4.csv", index=False)

    # DEV-3 (post hoc, after the accuracy review): Q4 stratified by disease group; disease-name composition
    st = []
    for lv, g in p.groupby("disease_group"):
        a, b_ = g[g.sampled == 1], g[g.sampled == 0]
        st.append({"stratum": lv, "n": len(g), "confirmed_sampled": int(a.confirmed.sum()), "n_sampled": len(a),
                   "confirmed_not_sampled": int(b_.confirmed.sum()), "n_not_sampled": len(b_),
                   "share_sampled": a.confirmed.mean() if len(a) else np.nan,
                   "share_not_sampled": b_.confirmed.mean() if len(b_) else np.nan})
    mh = mh_stratified(p, "disease_group", "sampled", "confirmed")
    st.append({"stratum": "mantel_haenszel", "n": len(p), **mh})
    pd.DataFrame(st).to_csv(O / "q4_stratified.csv", index=False)
    (p.groupby(["disease_group", "disease"]).size().rename("n").reset_index()
     .sort_values(["disease_group", "n"], ascending=[True, False]).to_csv(O / "disease_group_names.csv", index=False))

    # display pooling (single source)
    cnt = p.state.value_counts()
    pool = pd.DataFrame({"state": cnt.index, "n": cnt.values})
    pool["display_state"] = np.where(pool.n < 10, POOLED, pool.state)
    pool.to_csv(O / "display_pooling.csv", index=False)
    pmap = pool.set_index("state").display_state
    p["display_state"] = p.state.map(pmap)
    s = p[p.sampled == 1].copy()

    # Table 2: by disease group and by ID year
    t2 = []
    for dim in ("disease_group", "id_year"):
        for lv, g in p.groupby(dim):
            gs = g[g.sampled == 1]
            r = gs.water_result.isin(RESULTED)
            t2.append({"dimension": dim, "level": lv, "n": len(g), "sampled": int(g.sampled.sum()),
                       "share_sampled": g.sampled.mean(), "result_stated": int(r.sum()),
                       "any_unsat": int((gs.water_result == "any_unsatisfactory").sum()),
                       "share_unsat_of_resulted": (gs.water_result == "any_unsatisfactory").sum() / r.sum()
                       if r.sum() else np.nan,
                       "method_named": int((gs.test_method != "not_stated").sum()),
                       "lab_named": int((gs.water_lab_type != "not_stated").sum()),
                       "confirmed": int(g.confirmed.sum())})
    pd.DataFrame(t2).to_csv(O / "table2.csv", index=False)

    # Table 3: States
    t3 = []
    for lv, g in p.groupby("display_state"):
        gs = g[g.sampled == 1]
        r = gs.water_result.isin(RESULTED)
        lo, hi = wilson(int(g.sampled.sum()), len(g))
        u = int((gs.water_result == "any_unsatisfactory").sum())
        t3.append({"display_state": lv, "n_states": int(g.state.nunique()), "n": len(g), "sampled": int(g.sampled.sum()),
                   "share_sampled": g.sampled.mean(), "lo": lo, "hi": hi, "result_stated": int(r.sum()),
                   "any_unsat": u, "share_unsat_of_resulted": u / r.sum() if r.sum() else np.nan})
    t3 = pd.DataFrame(t3).sort_values(["display_state"], key=lambda x: x.eq(POOLED).astype(str) + x)
    t3.to_csv(O / "table3.csv", index=False)
    # plan section 3: Q1 by State repeated without the State-prefix mismatches (same display pooling)
    mm = pd.read_csv(O / "state_prefix_mismatch.csv").id
    t3s = []
    for lv, g in p[~p.id.isin(mm)].groupby("display_state"):
        lo, hi = wilson(int(g.sampled.sum()), len(g))
        t3s.append({"display_state": lv, "n": len(g), "sampled": int(g.sampled.sum()), "share_sampled": g.sampled.mean(),
                    "lo": lo, "hi": hi})
    pd.DataFrame(t3s).to_csv(O / "table3_sensitivity.csv", index=False)

    # Q5 bivariate
    p["case_band"] = case_band(p.cases)
    p["any_death"] = (pd.to_numeric(p.deaths, errors="coerce") > 0).map({True: "yes", False: "no"})
    b = []
    for dim in ("disease_group", "id_year", "case_band", "any_death", "display_state"):
        pv = chi_p(p, dim, "sampled")
        for lv, g in p.groupby(dim):
            lo, hi = wilson(int(g.sampled.sum()), len(g))
            b.append({"dimension": dim, "level": lv, "n": len(g), "k": int(g.sampled.sum()), "share": g.sampled.mean(),
                      "lo": lo, "hi": hi, "chi2_p": pv})
    pd.DataFrame(b).to_csv(O / "q5_bivariate.csv", index=False)

    # Q5 model and sensitivity
    for name, d in (("gee", p), ("gee_sensitivity",
                                p[~p.id.isin(pd.read_csv(O / "state_prefix_mismatch.csv").id)])):
        g = gee_sampling(d)
        for k, v in g.attrs.items():
            g[k] = v
        g.to_csv(O / f"{name}.csv", index=False)
    g = gee_sampling(p, year_categorical=True)  # DEV-3 post hoc: year as categories (non-monotonic pattern)
    for k, v in g.attrs.items():
        g[k] = v
    g.to_csv(O / "gee_year_categorical.csv", index=False)

    # Q6 delay
    dd = pd.to_numeric(p.delay_days, errors="coerce")
    ex = p[dd.notna() & ((dd < 0) | (dd > 365))]
    ex[["id", "state", "disease", "start_date", "report_date", "delay_days"]].to_csv(O / "delay_excluded.csv", index=False)
    ok = p[dd.between(0, 365)].copy()
    ok["all"] = "all"
    parts = []
    for dim in ("all", "id_year", "disease_group", "display_state"):
        t = delay_summary(ok, [dim]).rename(columns={dim: "level"})
        t.insert(0, "dimension", "state" if dim == "display_state" else dim)
        parts.append(t)
    pd.concat(parts).to_csv(O / "delay.csv", index=False)
    print(pd.DataFrame(q).head(8).round(3).to_string(index=False))


if __name__ == "__main__":
    main()
