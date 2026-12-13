import re
import subprocess
from pathlib import Path

import pandas as pd

from wot.archive import parse_listing, week_coverage, sha256_file

ROOT = Path(__file__).resolve().parents[1]
FIX = Path(__file__).parent / "fixtures"


def test_parse_listing_handles_both_name_patterns():
    df = parse_listing((FIX / "listing_snippet.html").read_text(encoding="utf-8"))
    assert set(df["year"]) == {2023, 2024}
    assert df["week"].dtype.kind == "i"
    assert ((df.year == 2024) & (df.week == 12) & df.file.str.match(r"week12_\d+\.pdf")).any()
    assert ((df.year == 2023) & (df.week == 10)).any()
    assert df.url.str.startswith("https://ncdc.mohfw.gov.in/uploads/weekly_outbreaks/").all()
    assert not df.duplicated(["year", "week", "file"]).any()


def test_week_coverage_lists_missing_weeks():
    df = pd.DataFrame({"year": 2023, "week": [w for w in range(1, 53) if w not in (5, 9)]})
    cov = week_coverage(df, years=[2023])
    row = cov.iloc[0]
    assert row.listed_weeks == 50 and row.missing_weeks == "5;9"


def test_sha256_file(tmp_path):
    p = tmp_path / "a.bin"
    p.write_bytes(b"abc")
    assert sha256_file(p) == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"


def test_manifest_hashes_when_present():
    m = ROOT / "data" / "pdf_manifest.csv"
    if not m.exists():
        return
    df = pd.read_csv(m, dtype=str, keep_default_na=False)
    ok = df[df.status == "ok"]
    assert ok.sha256.str.fullmatch(r"[0-9a-f]{64}").all()


def test_no_pdf_tracked():
    out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
    assert not [f for f in out if f.lower().endswith(".pdf")]
