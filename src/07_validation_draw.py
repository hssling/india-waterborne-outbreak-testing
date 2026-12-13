"""Phase 2 Task 2: draw the 300-outbreak validation sample (seed 3622) and write three blind reader packets."""
from pathlib import Path

import pandas as pd

from wot.validate import DEFINITIONS, draw_sample
from wot.fields import ALL_FIELDS

ROOT = Path(__file__).resolve().parents[1]
FEAS = {(2022, 30), (2023, 30), (2024, 20), (2025, 30)}
TABLE = "state,district,disease,cases,deaths,start_date,report_date"


def main():
    o = pd.read_csv(ROOT / "outputs" / "outbreaks_coded.csv")
    s = draw_sample(o, 300, 3622, exclude_weeks=FEAS)
    s[["id", "id_year", "first_report"]].to_csv(ROOT / "data" / "validation_ids.csv", index=False)
    notes = pd.read_parquet(ROOT / "data_local" / "notes_study.parquet")
    notes = notes[notes.report_year >= 2022].sort_values(["report_year", "report_week"], kind="stable")
    e = pd.read_csv(ROOT / "outputs" / "entries_all.csv")
    e = e[e.report_year >= 2022].sort_values(["report_year", "report_week"], kind="stable").drop_duplicates("id")
    loc = e.set_index("id")[["report_year", "report_week", "page"]]
    man = pd.read_csv(ROOT / "data" / "pdf_manifest.csv")
    files = {(r.year, r.week): f"data_raw/ncdc/{r.year}/{r.file}" for r in man.itertuples()}
    s = s.sample(frac=1, random_state=3622).reset_index(drop=True)  # mix years across packets
    for k in range(3):
        part = s.iloc[k * 100:(k + 1) * 100]
        out = ["# Blind reading packet " + str(k + 1), "", DEFINITIONS, "",
               "Part A (note coding): code the notes of each outbreak (all its notes together) by the rules above.",
               "Part B (table check): open the PDF named for the outbreak (repository-relative path) with PyMuPDF, "
               "find the ID on the page given (or the next page if the row continues), and transcribe the table "
               "row as printed: " + TABLE + " (dates as printed). Do not copy anything from this packet for Part B.",
               "", "Return one CSV with header: id," + ",".join(ALL_FIELDS) + "," + TABLE, ""]
        for r in part.itertuples():
            y, w, pg = loc.loc[r.id]
            out.append(f"## {r.id}")
            out.append(f"PDF: {files[(int(y), int(w))]} page {int(pg)} (1-based)")
            texts = notes[notes["id"] == r.id].note.fillna("").tolist()
            for i, t in enumerate(texts, 1):
                out.append(f"Note {i}: {t}")
            out.append("")
        (ROOT / "data_local" / f"validation_packet_{k + 1}.md").write_text("\n".join(out), encoding="utf-8")
    print(s.id_year.value_counts().sort_index().to_dict())


if __name__ == "__main__":
    main()
