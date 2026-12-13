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


def rule_rows(ids):
    c = pd.read_csv(ROOT / "outputs" / "outbreaks_coded.csv").set_index("id").loc[ids].reset_index()
    out = c[["id"] + ALL_FIELDS].copy()
    for f in ALL_FIELDS:
        out[f] = out[f].map(_norm)
    return out, c


def main(stage):
    ids = pd.read_csv(ROOT / "data" / "validation_ids.csv").id.tolist()
    reader = merged_reader()
    assert set(reader.id) == set(ids) and len(reader) == 300
    reader[["id"] + ALL_FIELDS].to_csv(ROOT / "data" / "validation_reader.csv", index=False)
    rule, coded = rule_rows(ids)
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


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "score")
