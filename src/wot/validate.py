"""Validation sample, blind reader packet, comparison and scoring."""
import pandas as pd
from sklearn.metrics import cohen_kappa_score

from wot.fields import VOCAB, COUNTS, INDICATORS, ALL_FIELDS

DEFINITIONS = """Rules for reading (apply to the notes only; when the note does not say, choose the 'no mention' / 'not stated' value):
- water_sampled: yes (drinking-water samples collected or tested) | no_mention | stated_not_done (the note says no water sample was taken).
- n_water_samples: number of water samples stated (digits only), blank if not stated. n_unsatisfactory: number stated unfit / non-potable / unsatisfactory / contaminated / coliform or E. coli positive; 0 if all stated satisfactory; blank if not stated.
- water_result: any_unsatisfactory | all_satisfactory | pending (the note says the water result is awaited or pending) | no_result_stated (water sampled or sent, but no result and no 'awaited') | not_applicable (water not sampled).
- test_method: mpn | h2s | culture | other | not_stated | not_applicable.
- water_lab_type: dphl (district public health laboratory) | medical_college | phed_jal_shakti (PHED, Jal Shakti, water board or water-supply department laboratory) | other | not_stated | not_applicable.
- clinical_confirmed: positive (a pathogen found in stool, blood, serum or rectal swab) | tested_negative | pending (patient samples collected or sent, no result given) | not_stated.
- 0/1 indicators. Source attributed in the note: src_pipeline (leak, cross-connection, sewage mixing in pipeline), src_well_handpump, src_open (pond, river, stream, open well, spring), src_tanker, src_other. Action recorded: act_chlorination (chlorination, bleaching powder, halogen or chlorine tablets), act_pipeline_repair, act_source_closure (source closed, sealed or disinfected and stopped), act_other (any other water-related action)."""


def draw_sample(outbreaks: pd.DataFrame, n: int, seed: int, exclude_weeks=frozenset(), exclude_ids=frozenset()) -> pd.DataFrame:
    o = outbreaks[outbreaks.disease_class == "waterborne"].copy()
    wk = o.first_report.str.extract(r"(\d{4})-w(\d+)").astype(int)
    keep = ~pd.Series([(a, b) in exclude_weeks for a, b in zip(wk[0], wk[1])], index=o.index) & ~o.id.isin(exclude_ids)
    o = o[keep]
    years = sorted(o.id_year.unique())
    per = n // len(years)
    parts = [o[o.id_year == y].sample(n=per, random_state=seed) for y in years]
    return pd.concat(parts).sort_values(["id_year", "id"]).reset_index(drop=True)


def reader_packet(sample: pd.DataFrame, notes: dict) -> str:
    out = ["# Blind reading packet", "", DEFINITIONS, "",
           "Return one CSV row per outbreak with columns: id," + ",".join(ALL_FIELDS)
           + ",state,district,disease,cases,deaths,start_date,report_date", ""]
    for r in sample.itertuples():
        out.append(f"## {r.id}")
        out.append(f"Table: State {r.state}; District {r.district}; Disease {r.disease}; Cases {r.cases}; "
                   f"Deaths {r.deaths}; Start {r.start_date}; Reported {r.report_date}")
        for i, t in enumerate(notes.get(r.id, []), 1):
            out.append(f"Note {i}: {t}")
        out.append("")
    return "\n".join(out)


def _norm(x):
    return "" if pd.isna(x) else str(x).strip()


def compare(rule: pd.DataFrame, other: pd.DataFrame) -> pd.DataFrame:
    a, b = rule.set_index("id"), other.set_index("id")
    rows = []
    for i in a.index.intersection(b.index):
        for f in ALL_FIELDS:
            if _norm(a.at[i, f]) != _norm(b.at[i, f]):
                rows.append({"id": i, "field": f, "rule": _norm(a.at[i, f]), "other": _norm(b.at[i, f])})
    return pd.DataFrame(rows, columns=["id", "field", "rule", "other"])


def score(rule: pd.DataFrame, reference: pd.DataFrame) -> pd.DataFrame:
    a, b = rule.set_index("id"), reference.set_index("id")
    ids = a.index.intersection(b.index)
    rows = []
    for f in ALL_FIELDS:
        x = [_norm(v) for v in a.loc[ids, f]]
        y = [_norm(v) for v in b.loc[ids, f]]
        acc = sum(p == q for p, q in zip(x, y)) / len(ids) if len(ids) else float("nan")
        kap = 1.0 if x == y else cohen_kappa_score(x, y)
        rows.append({"field": f, "n": len(ids), "accuracy": acc, "kappa": kap})
    return pd.DataFrame(rows)
