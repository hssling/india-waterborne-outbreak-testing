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
    if x is None or (isinstance(x, float) and pd.isna(x)):
        return ""
    t = str(x).strip()
    if t.lower() == "nan":
        return ""
    try:
        f = float(t)
        if f.is_integer():
            return str(int(f))
    except ValueError:
        pass
    return t


def compare(rule: pd.DataFrame, other: pd.DataFrame) -> pd.DataFrame:
    a, b = rule.set_index("id"), other.set_index("id")
    rows = []
    for i in a.index.intersection(b.index):
        for f in ALL_FIELDS:
            if _norm(a.at[i, f]) != _norm(b.at[i, f]):
                rows.append({"id": i, "field": f, "rule": _norm(a.at[i, f]), "other": _norm(b.at[i, f])})
    return pd.DataFrame(rows, columns=["id", "field", "rule", "other"])


def score(rule: pd.DataFrame, reference: pd.DataFrame, acc_min=0.90, kappa_min=0.80, sparse=5) -> pd.DataFrame:
    """Accuracy and kappa per field against the reference. Counts are scored on accuracy alone; kappa is not used where
    the reference minority class has fewer than `sparse` entries (flagged by kappa_used = False)."""
    a, b = rule.set_index("id"), reference.set_index("id")
    ids = a.index.intersection(b.index)
    rows = []
    for f in ALL_FIELDS:
        x = [_norm(v) for v in a.loc[ids, f]]
        y = [_norm(v) for v in b.loc[ids, f]]
        acc = sum(p == q for p, q in zip(x, y)) / len(ids) if len(ids) else float("nan")
        kap = 1.0 if x == y else cohen_kappa_score(x, y)
        counts = pd.Series(y).value_counts()
        used = f not in COUNTS and len(counts) > 1 and counts.min() >= sparse
        ok = acc >= acc_min and (kap >= kappa_min if used else True)
        rows.append({"field": f, "n": len(ids), "accuracy": acc, "kappa": kap, "kappa_used": used, "passes": ok})
    return pd.DataFrame(rows)


def ab_sheet(rule: pd.DataFrame, reader: pd.DataFrame, seed: int):
    """Disagreements as A/B pairs in random order; the key saying which side is the rule is returned separately."""
    import numpy as np
    d = compare(rule, reader).reset_index(drop=True)
    rng = np.random.default_rng(seed)
    flip = rng.random(len(d)) < 0.5
    sheet = pd.DataFrame({"row": range(1, len(d) + 1), "id": d.id, "field": d.field,
                          "A": np.where(flip, d.other, d.rule), "B": np.where(flip, d.rule, d.other),
                          "decision": "", "reason": ""})
    key = pd.DataFrame({"row": sheet.row, "A_is": np.where(flip, "reader", "rule")})
    return sheet, key


def apply_adjudication(rule, reader, sheet, key) -> pd.DataFrame:
    """Reference = agreed values, with each disagreement replaced by the adjudicated choice (A, B or 'third:<value>')."""
    ref = rule.copy().set_index("id")
    for c in ref.columns:
        ref[c] = ref[c].map(_norm)
    k = key.set_index("row").A_is
    for r in sheet.itertuples():
        dec = str(r.decision).strip()
        if dec == "A":
            val = r.A
        elif dec == "B":
            val = r.B
        elif dec.startswith("third:"):
            val = dec.split(":", 1)[1]
        else:
            raise ValueError(f"row {r.row}: no decision")
        ref.at[r.id, r.field] = _norm(val)
    return ref.reset_index()
