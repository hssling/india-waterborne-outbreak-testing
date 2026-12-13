"""Part B: agreement of the parsed table fields with the blind readers' transcriptions of the 300 (first appearance)."""
from pathlib import Path

import pandas as pd

from wot.tablecheck import disagreements, table_agreement

ROOT = Path(__file__).resolve().parents[1]


def main():
    r = pd.concat([pd.read_csv(ROOT / "data_local" / f"validation_reader_{k}.csv", dtype=str, keep_default_na=False)
                   for k in (1, 2, 3)], ignore_index=True)
    r.columns = [c.strip() for c in r.columns]
    e = pd.read_csv(ROOT / "outputs" / "entries_all.csv", dtype=str, keep_default_na=False)
    e = e[e.report_year.astype(int) >= 2022]
    e = e.assign(y=e.report_year.astype(int), w=e.report_week.astype(int)).sort_values(["y", "w"], kind="stable")
    e = e.drop_duplicates("id")
    t = table_agreement(e, r)
    t.to_csv(ROOT / "outputs" / "validation_table_agreement.csv", index=False)
    disagreements(e, r).to_csv(ROOT / "data_local" / "table_disagreements.csv", index=False)
    print(t.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
