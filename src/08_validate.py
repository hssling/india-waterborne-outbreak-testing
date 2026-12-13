"""Phase 2 Task 3: merge blind readers, build the A/B adjudication sheet, and (once adjudicated) score the coder."""
import sys
from pathlib import Path

import pandas as pd

from wot.fields import ALL_FIELDS, VOCAB
from wot.validate import ab_sheet, apply_adjudication, compare, score, _norm

ROOT = Path(__file__).resolve().parents[1]
TABLE = ["state", "district", "disease", "cases", "deaths", "start_date", "report_date"]


def merged_reader():
    parts = [pd.read_csv(ROOT / "data_local" / f"validation_reader_{k}.csv", dtype=str, keep_default_na=False)
             for k in (1, 2, 3)]
    r = pd.concat(parts, ignore_index=True)
    r.columns = [c.strip() for c in r.columns]
    for f in ALL_FIELDS:
        r[f] = r[f].map(_norm)
    bad = {f: sorted(set(r[f]) - VOCAB[f]) for f in VOCAB if set(r[f]) - VOCAB[f]}
    assert not bad, bad
    return r


def rule_rows(ids, path=None):
    """Rule answers for ids; the 300 are scored against the frozen v0.1.0 rule answers (before DEV-2)."""
    c = pd.read_csv(path or ROOT / "outputs" / "outbreaks_coded.csv").set_index("id").loc[ids].reset_index()
    out = c[["id"] + ALL_FIELDS].copy()
    for f in ALL_FIELDS:
        out[f] = out[f].map(_norm)
    return out, c


def main(stage):
    ids = pd.read_csv(ROOT / "data" / "validation_ids.csv").id.tolist()
    reader = merged_reader()
    assert set(reader.id) == set(ids) and len(reader) == 300
    reader[["id"] + ALL_FIELDS].to_csv(ROOT / "data" / "validation_reader.csv", index=False)
    if stage == "revalidate":
        return revalidate()
    rule, coded = rule_rows(ids, ROOT / "data" / "validation_rule_answers_v0.1.0.csv")
    if stage == "sheet":
        sheet, key = ab_sheet(rule, reader[["id"] + ALL_FIELDS], seed=3625)
        sheet.to_csv(ROOT / "data_local" / "adjudication_sheet.csv", index=False)
        key.to_csv(ROOT / "data_local" / "adjudication_key.csv", index=False)
        print(len(sheet), "disagreements;", sheet.field.value_counts().to_dict())
        return
    sheet = pd.read_csv(ROOT / "data_local" / "adjudication_sheet.csv", dtype=str, keep_default_na=False)
    key = pd.read_csv(ROOT / "data_local" / "adjudication_key.csv")
    sheet["row"] = sheet.row.astype(int)
    ref = apply_adjudication(rule, reader[["id"] + ALL_FIELDS], sheet, key)
    ref.to_csv(ROOT / "data" / "validation_reference.csv", index=False)
    acc = score(rule, ref)
    acc.to_csv(ROOT / "outputs" / "validation_accuracy.csv", index=False)
    agree = score(rule, reader[["id"] + ALL_FIELDS]).rename(columns={"accuracy": "raw_agreement", "kappa": "raw_kappa"})
    agree[["field", "n", "raw_agreement", "raw_kappa"]].to_csv(ROOT / "outputs" / "validation_agreement.csv", index=False)
    rd = score(reader[["id"] + ALL_FIELDS], ref).rename(columns={"accuracy": "reader_accuracy", "kappa": "reader_kappa"})
    rd[["field", "reader_accuracy", "reader_kappa"]].to_csv(ROOT / "outputs" / "validation_reader_accuracy.csv", index=False)
    print(acc.round(3).to_string(index=False))


DEV2_FIELDS = ["clinical_confirmed", "src_other", "act_other"]


def revalidate(stage=None):
    """DEV-2 re-validation of the three corrected fields on the fresh 100 (same blind reading and A/B adjudication)."""
    ids = pd.read_csv(ROOT / "data" / "revalidation_ids.csv").id.tolist()
    r = pd.read_csv(ROOT / "data_local" / "revalidation_reader.csv", dtype=str, keep_default_na=False)
    r.columns = [c.strip() for c in r.columns]
    for f in ALL_FIELDS:
        r[f] = r[f].map(_norm)
    bad = {f: sorted(set(r[f]) - VOCAB[f]) for f in VOCAB if set(r[f]) - VOCAB[f]}
    assert not bad, bad
    assert sorted(r.id) == sorted(ids), "reader ids differ from the drawn 100"
    r[["id"] + ALL_FIELDS].to_csv(ROOT / "data" / "revalidation_reader.csv", index=False)
    rule, _ = rule_rows(ids)
    # only the three corrected fields are compared: the reader's other fields are set to the rule's values
    rd = rule.set_index("id").copy()
    rd[DEV2_FIELDS] = r.set_index("id").loc[rd.index, DEV2_FIELDS]
    rd = rd.reset_index()
    sheet_p, key_p = ROOT / "data_local" / "readj_sheet.csv", ROOT / "data_local" / "readj_key.csv"
    if not sheet_p.exists():
        sheet, key = ab_sheet(rule, rd, seed=3626)
        sheet.to_csv(sheet_p, index=False)
        key.to_csv(key_p, index=False)
        print(len(sheet), "disagreements;", sheet.field.value_counts().to_dict())
        return
    sheet = pd.read_csv(sheet_p, dtype=str, keep_default_na=False)
    sheet["row"] = sheet.row.astype(int)
    ref = apply_adjudication(rule, rd, sheet, pd.read_csv(key_p))
    ref.to_csv(ROOT / "data" / "revalidation_reference.csv", index=False)
    acc = score(rule, ref)
    acc = acc[acc.field.isin(DEV2_FIELDS)]
    acc.to_csv(ROOT / "outputs" / "revalidation_accuracy.csv", index=False)
    print(acc.round(3).to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "score")
