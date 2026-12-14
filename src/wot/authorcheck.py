"""DEV-4: the author's check of 60 of the 300 validation outbreaks (author-adjudicator differences, plan section 6)."""
import pandas as pd


def author_reference(reference: pd.DataFrame, corrections: pd.DataFrame, reading: pd.DataFrame) -> pd.DataFrame:
    """The adjudicated reference with the author's corrections and the author's reading of `culture` applied.

    corrections: id, field, adjudicated, author_value (the author's N marks).
    reading: id, adjudicated, author_reading for every reference row the adjudicator coded `culture`; the reading
    must agree with any author correction of the same row.
    """
    out = reference.set_index("id").copy()
    for r in corrections.itertuples(index=False):
        if out.loc[r.id, r.field] != r.adjudicated:
            raise ValueError(f"{r.id} {r.field}: reference holds {out.loc[r.id, r.field]!r}, not {r.adjudicated!r}")
        out.loc[r.id, r.field] = r.author_value
    tm = corrections[corrections.field == "test_method"].set_index("id").author_value
    for r in reading.itertuples(index=False):
        if r.id in tm.index and tm[r.id] != r.author_reading:
            raise ValueError(f"{r.id}: reading {r.author_reading!r} contradicts the author's correction {tm[r.id]!r}")
        if reference.set_index("id").loc[r.id, "test_method"] != r.adjudicated:
            raise ValueError(f"{r.id}: reading lists adjudicated {r.adjudicated!r}, reference differs")
        out.loc[r.id, "test_method"] = r.author_reading
    return out.reset_index()
