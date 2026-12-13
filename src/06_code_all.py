"""Phase 2 Task 1: code every 2022-2025 outbreak note with the frozen rules and combine appearances."""
from pathlib import Path

import pandas as pd

from wot.coding import code_outbreaks

ROOT = Path(__file__).resolve().parents[1]


def main():
    tf = pd.read_csv(ROOT / "outputs" / "outbreaks_tablefields.csv")
    notes = pd.read_parquet(ROOT / "data_local" / "notes_study.parquet")
    out = code_outbreaks(tf, notes)
    assert len(out) == len(tf)
    out.to_csv(ROOT / "outputs" / "outbreaks_coded.csv", index=False)
    w = out[out.disease_class == "waterborne"]
    print(len(out), "outbreaks;", len(w), "waterborne;", "no note at all:", int((out.n_notes == 0).sum()),
          "all notes empty:", int(((out.n_notes > 0) & (out.n_notes == out.n_note_empty)).sum()))


if __name__ == "__main__":
    main()
