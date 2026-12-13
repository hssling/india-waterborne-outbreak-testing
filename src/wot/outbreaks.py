"""Disease classes and the one-row-per-outbreak table (table fields only)."""
import re

import pandas as pd

FOOD = re.compile(r"(?i)food\s*(poison|borne|-borne)|salmonell")
NON_ENTERIC_HEP = re.compile(r"(?i)hepatit\w*\s*[-\s]?\(?\s*[bcd]\b")
WATER = re.compile(r"(?i)diarrh|cholera|hepatit|jaundice|typhoid|entericfever|shigell|dysenter|gastro-?enterit|norovirus")
STUDY_YEARS = range(2022, 2026)
MULTI_SPLIT = re.compile(r"\s*(?:,|;|\band\b)\s*")
STATES = ["Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat", "Haryana",
          "Himachal Pradesh", "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya",
          "Mizoram", "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura",
          "Uttar Pradesh", "Uttarakhand", "West Bengal", "Andaman and Nicobar Islands", "Chandigarh",
          "Dadra and Nagar Haveli and Daman and Diu", "Delhi", "Jammu and Kashmir", "Ladakh", "Lakshadweep", "Puducherry"]
_ALIAS = {"orissa": "Odisha", "pondicherry": "Puducherry", "dnhaveli": "Dadra and Nagar Haveli and Daman and Diu",
          "dadranagarhaveli": "Dadra and Nagar Haveli and Daman and Diu", "damandiu": "Dadra and Nagar Haveli and Daman and Diu",
          "newdelhi": "Delhi", "nctofdelhi": "Delhi", "uttaranchal": "Uttarakhand", "kerela": "Kerala", "jk": "Jammu and Kashmir", "dnhavelidamandiu": "Dadra and Nagar Haveli and Daman and Diu", "westbengalwestbengal": "West Bengal"}


def _key(x):
    x = x if isinstance(x, str) else ""
    x = re.sub(r"(?i)idsp|ncdc|\(ihip\)|\bthe\b|\band\b|&", " ", x)
    return re.sub(r"[^a-z]", "", x.lower())


_CANON = {_key(s): s for s in STATES}


def canonical_state(raw):
    import difflib
    k = _key(raw)
    if len(k) < 3:
        return None
    if k in _CANON:
        return _CANON[k]
    if k in _ALIAS:
        return _ALIAS[k]
    m = difflib.get_close_matches(k, list(_CANON) + list(_ALIAS), n=1, cutoff=0.85)
    if not m:
        return None
    return _CANON.get(m[0]) or _ALIAS[m[0]]


def disease_class(name: str) -> str:
    name = name or ""
    if FOOD.search(name):
        return "food_poisoning"
    squashed = re.sub(r"\s+", "", name)
    if NON_ENTERIC_HEP.search(name) and not re.search(r"(?i)hepatit\w*\s*[-\s]?\(?\s*[ae]\b", name):
        return "other"
    if WATER.search(squashed):
        return "waterborne"
    return "other"


def _id_year(i):
    try:
        return int(i.split("/")[2])
    except (IndexError, ValueError):
        return None


def build_outbreaks(entries: pd.DataFrame, state_codes: dict) -> pd.DataFrame:
    e = entries.copy()
    e["id_year"] = e["id"].map(_id_year)
    e = e[e.id_year.isin(STUDY_YEARS) & (e.report_year >= 2022)]
    e = e.sort_values(["report_year", "report_week"], kind="stable")
    out = []
    for oid, g in e.groupby("id", sort=False):
        first, last = g.iloc[0], g.iloc[-1]
        parts = [p for p in MULTI_SPLIT.split(str(first.district or "")) if p]
        delay = None
        if first.section == "current" and pd.notna(first.start_date) and pd.notna(first.report_date):
            delay = (pd.Timestamp(first.report_date) - pd.Timestamp(first.start_date)).days
        out.append({"id": oid, "id_year": int(first.id_year), "prefix": oid.split("/")[0],
                    "state": canonical_state(first.state_col) or state_codes.get(oid.split("/")[0]),
                    "state_source": "column" if canonical_state(first.state_col) else "prefix",
                    "district": parts[0] if parts else "", "multi_district": int(len(parts) > 1),
                    "disease": last.disease, "disease_first": first.disease, "disease_class": disease_class(last.disease), "disease_group": disease_group(last.disease),
                    "cases": pd.to_numeric(g.cases, errors="coerce").max(), "deaths": pd.to_numeric(g.deaths, errors="coerce").max(),
                    "start_date": first.start_date, "report_date": first.report_date, "section_first": first.section,
                    "first_report": f"{first.report_year}-w{int(first.report_week)}", "n_appearances": len(g),
                    "delay_days": delay})
    return pd.DataFrame(out)


def disease_group(name: str) -> str:
    """Model grouping of waterborne names: cholera, hepatitis, typhoid, else diarrhoeal."""
    name = name or ""
    if re.search(r"(?i)cholera", name):
        return "cholera"
    if re.search(r"(?i)hepatitis|jaundice", name):
        return "hepatitis"
    if re.search(r"(?i)typhoid|enteric\s*fever", name):
        return "typhoid"
    return "diarrhoeal"


def prefix_mismatch(outbreaks, state_codes):
    """Outbreaks whose resolved State differs from the State most often reported under their ID prefix."""
    o = outbreaks.copy()
    o["prefix_state"] = o.prefix.map(state_codes)
    m = o[o.prefix_state.notna() & (o.prefix_state != o.state)]
    return m[["id", "prefix", "state", "prefix_state", "disease_class"]].reset_index(drop=True)
