"""Part B check: parsed table fields against the blind readers' transcriptions from the PDFs."""
import re

import pandas as pd

PAIRS = [("state", "state_col", "state"), ("district", "district", "district"), ("disease", "disease", "disease"),
         ("cases", "cases", "cases"), ("deaths", "deaths", "deaths"), ("start_date", "start_raw", "start_date"),
         ("report_date", "report_raw", "report_date")]


def norm_text(v) -> str:
    return re.sub(r"[^a-z0-9]", "", str(v).lower()) if pd.notna(v) else ""


def norm_num(v) -> str:
    s = str(v).strip() if pd.notna(v) else ""
    try:
        return str(int(float(s))) if s else ""
    except ValueError:
        return s


def norm_date(v) -> str:
    s = re.sub(r"\s+", "", str(v)) if pd.notna(v) else ""
    m = re.fullmatch(r"(\d{1,2})[-./](\d{1,2})[-./](\d{2}|\d{4})", s)
    if not m:
        return s.lower()
    d, mo, y = m.groups()
    y = int(y) + 2000 if len(y) == 2 else int(y)
    return f"{y:04d}-{int(mo):02d}-{int(d):02d}"


NORM = {"state": norm_text, "district": norm_text, "disease": norm_text, "cases": norm_num, "deaths": norm_num,
        "start_date": norm_date, "report_date": norm_date}


def table_agreement(parsed: pd.DataFrame, reader: pd.DataFrame) -> pd.DataFrame:
    a, b = parsed.set_index("id"), reader.set_index("id")
    ids = a.index.intersection(b.index)
    rows = []
    for name, pc, rc in PAIRS:
        x = [NORM[name](v) for v in a.loc[ids, pc]]
        y = [NORM[name](v) for v in b.loc[ids, rc]]
        rows.append({"field": name, "n": len(ids), "agreement": sum(p == q for p, q in zip(x, y)) / len(ids)})
    return pd.DataFrame(rows)


def disagreements(parsed: pd.DataFrame, reader: pd.DataFrame) -> pd.DataFrame:
    a, b = parsed.set_index("id"), reader.set_index("id")
    out = []
    for i in a.index.intersection(b.index):
        for name, pc, rc in PAIRS:
            if NORM[name](a.at[i, pc]) != NORM[name](b.at[i, rc]):
                out.append({"id": i, "field": name, "parsed": a.at[i, pc], "reader": b.at[i, rc]})
    return pd.DataFrame(out, columns=["id", "field", "parsed", "reader"])
