"""Download the NCDC weekly outbreak reports (2017-2026), hash them, and record week coverage.

PDFs go to data_raw/ncdc/<year>/ (git-ignored). A refused or failed request is recorded, not retried by other means.
"""
import datetime as dt
import time
import urllib.request
from pathlib import Path

import pandas as pd

from wot.archive import parse_listing, week_coverage, sha256_file, BASE

ROOT = Path(__file__).resolve().parents[1]
LISTING_URL = BASE + "/includes/WeeklyOutbreaks.php"
UA = {"User-Agent": "Mozilla/5.0 (research data check)"}
YEARS = range(2017, 2027)
STUDY_YEARS = [2022, 2023, 2024, 2025]


def fetch(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()


def main():
    raw = ROOT / "data_raw" / "ncdc"
    raw.mkdir(parents=True, exist_ok=True)
    html = fetch(LISTING_URL).decode("utf-8", "ignore")
    (raw / "listing.html").write_text(html, encoding="utf-8")
    lst = parse_listing(html)
    lst = lst[lst.year.isin(list(YEARS))]
    today = dt.date.today().isoformat()
    rows = []
    for r in lst.itertuples():
        p = raw / str(r.year) / r.file
        p.parent.mkdir(exist_ok=True)
        status = "ok"
        if not p.exists():
            try:
                b = fetch(r.url)
                if not b.startswith(b"%PDF"):
                    status = "not_pdf"
                else:
                    p.write_bytes(b)
                time.sleep(1)
            except Exception as e:  # recorded, not retried
                status = f"error:{type(e).__name__}"
        rows.append({"year": r.year, "week": r.week, "file": r.file, "url": r.url,
                     "sha256": sha256_file(p) if p.exists() else "", "bytes": p.stat().st_size if p.exists() else 0,
                     "accessed": today, "status": status})
    man = pd.DataFrame(rows)
    cov = week_coverage(lst, STUDY_YEARS)
    # one attempt per missing study week with the plain name pattern
    for i, c in cov.iterrows():
        notes = []
        for w in [int(x) for x in c.missing_weeks.split(";") if x]:
            url = f"{BASE}/uploads/weekly_outbreaks/{c.year}/week{w}.pdf"
            try:
                b = fetch(url)
                found = b.startswith(b"%PDF")
                notes.append(f"{w}:{'found' if found else 'not_pdf'}")
                if found:
                    q = raw / str(c.year) / f"week{w}.pdf"
                    q.write_bytes(b)
                    man = pd.concat([man, pd.DataFrame([{"year": c.year, "week": w, "file": q.name, "url": url,
                                                          "sha256": sha256_file(q), "bytes": q.stat().st_size,
                                                          "accessed": today, "status": "ok"}])], ignore_index=True)
            except Exception as e:
                notes.append(f"{w}:{type(e).__name__}")
            time.sleep(1)
        cov.loc[i, "note"] = "plain-name retry " + ",".join(notes) if notes else ""
    man.to_csv(ROOT / "data" / "pdf_manifest.csv", index=False)
    cov.to_csv(ROOT / "data" / "week_coverage.csv", index=False)
    print(man.groupby(["year", "status"]).size().to_string())
    print(cov.to_string())


if __name__ == "__main__":
    main()
