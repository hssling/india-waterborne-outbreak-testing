"""Code every appearance note of each 2022-2025 outbreak and combine the appearances."""
import pandas as pd

from wot.coder import code_note, combine


def code_outbreaks(tablefields: pd.DataFrame, notes: pd.DataFrame, strict_culture: bool = False) -> pd.DataFrame:
    members = set(tablefields["id"])
    n = notes[notes["id"].isin(members) & (notes.report_year >= 2022)].copy()
    n = n.sort_values(["report_year", "report_week"], kind="stable")
    coded = {}
    for oid, g in n.groupby("id", sort=False):
        texts = [t if isinstance(t, str) else "" for t in g.note]
        rows = [code_note(t, strict_culture=strict_culture) for t in texts]
        c = combine(rows)
        c["n_notes"] = len(texts)
        c["n_note_empty"] = sum(1 for t in texts if not t.strip())
        coded[oid] = c
    empty = combine([code_note("")])
    out = []
    for r in tablefields.itertuples(index=False):
        c = coded.get(r.id, {**empty, "n_notes": 0, "n_note_empty": 0})
        out.append({**r._asdict(), **c})
    return pd.DataFrame(out)
