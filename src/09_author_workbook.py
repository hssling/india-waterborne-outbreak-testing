"""Phase 2 Task 4: author check workbook - 60 of the 300 (seed 3624) with notes and the adjudicated reference."""
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font

from wot.fields import ALL_FIELDS

ROOT = Path(__file__).resolve().parents[1]


def main():
    ref = pd.read_csv(ROOT / "data" / "validation_reference.csv", dtype=str, keep_default_na=False)
    pick = ref.sample(n=60, random_state=3624).sort_values("id").reset_index(drop=True)
    pick[["id"]].to_csv(ROOT / "data" / "author_check_ids.csv", index=False)
    notes = pd.read_parquet(ROOT / "data_local" / "notes_study.parquet")
    notes = notes[notes.report_year >= 2022].sort_values(["report_year", "report_week"], kind="stable")
    wb = Workbook()
    ws = wb.active
    ws.title = "check"
    head = ["id", "notes"] + ALL_FIELDS + ["agree (Y/N)", "comment"]
    ws.append(head)
    for r in pick.itertuples(index=False):
        txt = "\n\n".join(f"Note {i}: {t}" for i, t in enumerate(notes[notes.id == r.id].note.fillna(""), 1))
        ws.append([r.id, txt] + [getattr(r, f) for f in ALL_FIELDS] + ["", ""])
    for c in ws[1]:
        c.font = Font(bold=True)
    ws.column_dimensions["A"].width = 22
    ws.column_dimensions["B"].width = 90
    for row in ws.iter_rows(min_row=2):
        row[1].alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "C2"
    g = wb.create_sheet("how to check")
    for line in ["Read the notes of each outbreak and the coded values beside them.",
                 "Mark Y if every coded value is what you would code from the notes; otherwise N and say which field "
                 "and what value in the comment.",
                 "The coding definitions are in docs/ANALYSIS_PLAN.md section 5 (and DEFINITIONS in src/wot/validate.py).",
                 "Values: water_sampled yes/no_mention/stated_not_done; water_result any_unsatisfactory/"
                 "all_satisfactory/pending/no_result_stated/not_applicable; counts blank when not stated; "
                 "indicators 0/1."]:
        g.append([line])
    g.column_dimensions["A"].width = 120
    wb.save(ROOT / "outputs" / "author_check_workbook.xlsx")
    print(len(pick), "entries")


if __name__ == "__main__":
    main()
