"""Listing parser, week coverage and hashing for the NCDC weekly outbreak reports."""
import hashlib
import re
from pathlib import Path

import pandas as pd

BASE = "https://ncdc.mohfw.gov.in"
LINK_RE = re.compile(r'href="(/uploads/weekly_outbreaks/(\d{4})/(week(\d+)(?:_\d+)?\.pdf))"')


def parse_listing(html: str) -> pd.DataFrame:
    rows = [{"year": int(y), "week": int(w), "file": f, "url": BASE + path}
            for path, y, f, w in LINK_RE.findall(html)]
    df = pd.DataFrame(rows, columns=["year", "week", "file", "url"]).drop_duplicates(["year", "week", "file"])
    return df.astype({"year": int, "week": int}).sort_values(["year", "week"]).reset_index(drop=True)


def week_coverage(listing: pd.DataFrame, years) -> pd.DataFrame:
    out = []
    for y in years:
        weeks = set(listing.loc[listing.year == y, "week"].astype(int))
        missing = [w for w in range(1, 53) if w not in weeks]
        out.append({"year": y, "listed_weeks": len(weeks), "missing_weeks": ";".join(map(str, missing)), "note": ""})
    return pd.DataFrame(out)


def sha256_file(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()
