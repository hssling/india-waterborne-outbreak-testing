"""Parse every archived report. Table fields -> outputs/entries_all.csv (no note text).
Notes -> data_local/notes_dev.parquet (2017-2021) and data_local/notes_study.parquet (2022-2026, not read before the freeze)."""
import re
from pathlib import Path

import pandas as pd

from wot.parse import parse_report, stated_total

ROOT = Path(__file__).resolve().parents[1]
DEV_YEARS = range(2017, 2022)


def main():
    man = pd.read_csv(ROOT / "data" / "pdf_manifest.csv")
    man = man[man.status == "ok"]
    rows, audit = [], []
    for r in man.itertuples():
        p = ROOT / "data_raw" / "ncdc" / str(r.year) / r.file
        E = parse_report(p, r.year, r.week)
        s = stated_total(p)
        n = sum(e["section"] in ("current", "late") for e in E)
        audit.append({"year": r.year, "week": r.week, "parsed_ids": len(E), "parsed_current_late": n,
                      "stated_total": s, "match": "" if s is None else ("yes" if s == n else "no")})
        rows += E
    df = pd.DataFrame(rows)
    (ROOT / "data_local").mkdir(exist_ok=True)
    notes = df[["id", "report_year", "report_week", "section", "note"]]
    notes[notes.report_year.isin(DEV_YEARS)].to_parquet(ROOT / "data_local" / "notes_dev.parquet", index=False)
    notes[~notes.report_year.isin(DEV_YEARS)].to_parquet(ROOT / "data_local" / "notes_study.parquet", index=False)
    df.drop(columns=["note"]).to_csv(ROOT / "outputs" / "entries_all.csv", index=False)
    pd.DataFrame(audit).to_csv(ROOT / "outputs" / "parse_audit.csv", index=False)
    a = pd.DataFrame(audit)
    print(a.groupby("year").agg(reports=("week", "size"), entries=("parsed_ids", "sum"),
                                stated_missing=("stated_total", lambda x: x.isna().sum()),
                                mismatches=("match", lambda x: (x == "no").sum())).to_string())


if __name__ == "__main__":
    main()
