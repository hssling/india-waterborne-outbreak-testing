"""Rule coder accuracy against the designer's 250 development labels (2017-2021 only)."""
from pathlib import Path

import pandas as pd

from wot.coder import code_note
from wot.fields import ALL_FIELDS
from wot.validate import score

ROOT = Path(__file__).resolve().parents[1]


def main():
    lab = pd.read_csv(ROOT / "data" / "dev_labels.csv", dtype=str, keep_default_na=False)
    n = pd.read_parquet(ROOT / "data_local" / "notes_dev.parquet")
    n["key"] = n["id"] + "|" + n.report_year.astype(str) + "|" + n.report_week.astype(str)
    notes = n.drop_duplicates("key").set_index("key").note
    assert set(lab.key) <= set(notes.index)
    assert notes.index.str.split("|").str[1].astype(int).max() <= 2021
    rows = []
    for k in lab.key:
        r = code_note(notes[k])
        rows.append({"id": k, **{f: ("" if r[f] is None else str(r[f])) for f in ALL_FIELDS}})
    rule = pd.DataFrame(rows)
    ref = lab.rename(columns={"key": "id"})
    s = score(rule, ref)
    s.to_csv(ROOT / "outputs" / "dev_accuracy.csv", index=False)
    rule.to_csv(ROOT / "data_local" / "dev_rule_output.csv", index=False)
    print(s.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
