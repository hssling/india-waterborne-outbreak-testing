import json
from pathlib import Path

from wot.parse import parse_pages, parse_date, ID_RE

FIX = Path(__file__).parent / "fixtures"


def load(name):
    return [(list(map(tuple, p["words"])), list(map(tuple, p["hs"])), list(map(tuple, p["vs"])))
            for p in json.loads((FIX / f"{name}.json").read_text())]


def by_id(entries):
    return {e["id"]: e for e in entries}


def test_note_wrapped_across_page_break_is_rejoined():
    E = by_id(parse_pages(load("2017_w15_p5-6")))
    e = E["TN/CUD/2017/15/0505"]
    assert e["continued"] == 1
    assert "Water samples found non-potable at DPHL Salem" in e["note"]
    assert e["note"].endswith("Health education given.")


def test_section_title_band_is_not_note_text_and_sets_late():
    E = parse_pages(load("2017_w1_p6-7"))
    assert all("REPORTED LATE" not in e["note"] and not e["note"].endswith(" LATE") for e in E)
    assert by_id(E)["KL/MLP/2017/1/0021"]["section"] == "late"


def test_downtime_table_is_late_and_has_no_reporting_date():
    E = by_id(parse_pages(load("2018_w40_p4-5")))
    e = E["AS/BKA/2018/40/1332"]
    assert e["section"] == "late" and e["report_date"] is None and e["start_date"] == "2018-08-25"


def test_split_header_label_case_s_maps_cases_column():
    E = by_id(parse_pages(load("2017_w13_p8")))
    assert E["AS/DBG/2017/13/0436"]["cases"] is not None
    assert E["AS/DBG/2017/13/0436"]["deaths"] == 0


def test_fields_and_ids():
    E = parse_pages(load("2017_w1_p6-7"))
    assert E and all(ID_RE.match(e["id"]) for e in E)
    assert all(isinstance(e["cases"], (int, type(None))) for e in E)


def test_parse_date_variants():
    assert parse_date("20-07- 2025") == "2025-07-20"
    assert parse_date("24-07-22") == "2022-07-24"
    assert parse_date("31.12.16") == "2016-12-31"
    assert parse_date("NR") is None
    assert parse_date("2211-17") is None
    assert parse_date("20-18-18") is None
    assert parse_date("???") is None


def test_stray_border_rectangle_does_not_set_table_left():
    from wot.parse import _table_left
    hs = [(34.5, 800, 20)] + [(40.0, 128, y) for y in (60, 120, 180, 240)]
    assert abs(_table_left(hs) - 40.0) < 1e-6


def test_entries_output_never_carries_note_text():
    import pandas as pd
    p = Path(__file__).resolve().parents[1] / "outputs" / "entries_all.csv"
    if p.exists():
        assert "note" not in pd.read_csv(p, nrows=5).columns


def test_two_tables_with_different_left_edges_on_one_page():
    # structure-only fixture from a 2025 report: rulings plus left-hand table words (no comments column)
    E = by_id(parse_pages(load("2025_w2_p14_structure")))
    assert {"AR/PKK/2025/02/34", "MP/CHH/2025/02/35"} <= set(E)


def test_tall_row_running_past_page_bottom_is_parsed():
    # 2025 layout: one outbreak per page, row ruled from y=0 to beyond the page; structure-only fixture
    E = by_id(parse_pages(load("2025_w38_tallrow_structure")))
    assert "MH/NAG/2025/38/1771" in E
    assert E["MH/NAG/2025/38/1771"]["district"] == "Nagpur"


def test_parse_date_rejects_impossible_calendar_dates():
    assert parse_date("31-02-23") is None
    assert parse_date("29-02-24") == "2024-02-29"
