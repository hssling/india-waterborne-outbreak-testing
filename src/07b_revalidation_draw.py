"""DEV-2 re-validation: a fresh 100 waterborne outbreaks (seed 3623; 25 per ID year), excluding the 300 and the
feasibility weeks, with one blind packet (Part A only: the table fields were checked on the 300)."""
from pathlib import Path

import pandas as pd

from wot.validate import DEFINITIONS, draw_sample
from wot.fields import ALL_FIELDS

ROOT = Path(__file__).resolve().parents[1]
FEAS = {(2022, 30), (2023, 30), (2024, 20), (2025, 30)}


def main():
    o = pd.read_csv(ROOT / "outputs" / "outbreaks_coded.csv")
    first = pd.read_csv(ROOT / "data" / "validation_ids.csv").id
    s = draw_sample(o, 100, 3623, exclude_weeks=FEAS, exclude_ids=frozenset(first))
    s[["id", "id_year", "first_report"]].to_csv(ROOT / "data" / "revalidation_ids.csv", index=False)
    notes = pd.read_parquet(ROOT / "data_local" / "notes_study.parquet")
    notes = notes[notes.report_year >= 2022].sort_values(["report_year", "report_week"], kind="stable")
    s = s.sample(frac=1, random_state=3623).reset_index(drop=True)
    out = ["# Blind reading packet (re-validation)", "", DEFINITIONS, "",
           "Code the notes of each outbreak (all its notes together) by the rules above.", "",
           "Return one CSV with header: id," + ",".join(ALL_FIELDS), ""]
    for r in s.itertuples():
        out.append(f"## {r.id}")
        for i, t in enumerate(notes[notes["id"] == r.id].note.fillna("").tolist(), 1):
            out.append(f"Note {i}: {t}")
        out.append("")
    (ROOT / "data_local" / "revalidation_packet.md").write_text("\n".join(out), encoding="utf-8")
    print(s.id_year.value_counts().sort_index().to_dict())


if __name__ == "__main__":
    main()
