"""Parse NCDC weekly outbreak reports into one record per appearance of an outbreak ID.

Rows are found from the table's ruling (short horizontal rectangles or lines in the ID column);
columns from the vertical rulings of the header row, named by the header labels. Words are
assigned to a cell by their centre. A band with no ID at the top of a page continues the previous entry.
"""
import re
from pathlib import Path

ID_RE = re.compile(r"^[A-Z]{2,3}/[A-Z0-9]{2,5}/\d{4}/\d{1,2}/\d{1,5}$")
ID_SEARCH = re.compile(r"[A-Z]{2,3}/[A-Z0-9]{2,5}/\d{4}/\d{1,2}/\d{1,5}")
HEADER_KEYS = [("id", r"unique"), ("state_col", r"state"), ("district", r"district"), ("disease", r"disease|illness"),
               ("cases", r"cases"), ("deaths", r"death"), ("start_date", r"start"), ("report_date", r"reporting"),
               ("status", r"status"), ("note", r"comment|action")]
SECTION_PATTERNS = [("late", re.compile(r"(?i)reported\s+late|downtime")), ("follow_up", re.compile(r"(?i)follow\s*-?\s*up"))]
NUM_RE = re.compile(r"^\d+$")


def parse_date(s):
    if s is None:
        return None
    s = re.sub(r"\s+", "", str(s)).replace(".", "-").replace("/", "-")
    m = re.fullmatch(r"(\d{1,2})-(\d{1,2})-(\d{2}|\d{4})", s)
    if not m:
        return None
    d, mo, y = int(m.group(1)), int(m.group(2)), m.group(3)
    y = int(y) + 2000 if len(y) == 2 else int(y)
    import datetime as _dt
    try:
        return _dt.date(y, mo, d).isoformat()
    except ValueError:
        return None


def _num(s):
    s = re.sub(r"\s+", "", s or "")
    return int(s) if NUM_RE.match(s) else None


def _rulings(page):
    hs, vs = [], []
    for dr in page.get_drawings():
        for it in dr["items"]:
            if it[0] == "re":
                r = it[1]
                if r.height < 2.5 and r.width > 5:
                    hs.append((r.x0, r.x1, (r.y0 + r.y1) / 2))
                elif r.width < 2.5 and r.height > 5:
                    vs.append(((r.x0 + r.x1) / 2, r.y0, r.y1))
            elif it[0] == "l":
                a, b = it[1], it[2]
                if abs(a.y - b.y) < 1 and abs(a.x - b.x) > 5:
                    hs.append((min(a.x, b.x), max(a.x, b.x), a.y))
                elif abs(a.x - b.x) < 1 and abs(a.y - b.y) > 5:
                    vs.append((a.x, min(a.y, b.y), max(a.y, b.y)))
    return hs, vs


def _table_left(hs, min_count=3):
    """Leftmost x of horizontal rulings that recurs (a stray border rectangle is ignored)."""
    xs = sorted(h[0] for h in hs)
    for x in xs:
        if sum(abs(y - x) < 3 for y in xs) >= min_count:
            return x
    return xs[0]


def _cluster(vals, tol=2.0):
    out = []
    for v in sorted(vals):
        if not out or v - out[-1] > tol:
            out.append(v)
    return out


def _band_text(words, y0, y1, x0=-1e9, x1=1e9):
    sel = [w for w in words if y0 <= (w[1] + w[3]) / 2 < y1 and x0 <= (w[0] + w[2]) / 2 < x1]
    sel.sort(key=lambda w: (round(w[1] / 3), w[0]))
    return " ".join(w[4] for w in sel)


def _columns(words, vs, band):
    y0, y1 = band
    xs = _cluster([x for x, a, b in vs if a < y1 - 1 and b > y0 + 1])
    if len(xs) < 4:
        return None
    cols = {}
    for left, right in zip(xs, xs[1:]):
        label = re.sub(r"\s+", "", _band_text(words, y0, y1, left, right).lower())
        for key, pat in HEADER_KEYS:
            if key not in cols and re.search(pat, label):
                cols[key] = (left, right)
                break
    return cols if {"id", "disease", "note"} <= set(cols) else None


def parse_pages(pages, report_year=None, report_week=None):
    """pages: list of (words, hs, vs) per page. Returns list of entry dicts."""
    entries, cols, section = [], None, "current"
    for pno, (words, hs, vs) in enumerate(pages, start=1):
        if not hs:
            continue
        left = _table_left(hs)
        seps = _cluster([h[2] for h in hs if h[0] < left + 15])
        if vs:  # rows ruled beyond the first/last horizontal rule (row split by a page break, or taller than the page)
            vmin, vmax = min(v[1] for v in vs), max(v[2] for v in vs)
            if vmin < seps[0] - 5:
                seps = [vmin] + seps
            if vmax > seps[-1] + 5:
                seps = seps + [vmax]
        # section titles anywhere on the page, ordered by y
        lines = {}
        for w in words:
            lines.setdefault(round(w[1] / 4), []).append(w)
        events = []
        for _, ws in lines.items():
            txt = " ".join(x[4] for x in sorted(ws, key=lambda x: x[0]))
            for name, pat in SECTION_PATTERNS:
                if pat.search(txt):
                    events.append((min(x[1] for x in ws), name))
        events.sort()
        first_band_on_page = True
        for y0, y1 in zip(seps, seps[1:]):
            if y1 - y0 < 4:
                continue
            for ey, name in events:
                if ey < y1:
                    section = name
            full = _band_text(words, y0, y1)
            if not ID_SEARCH.search(full.replace(" ", "")) and any(p.search(full) for _, p in SECTION_PATTERNS):
                first_band_on_page = False
                continue
            c = _columns(words, vs, (y0, y1))
            if c is not None:
                cols = c
                first_band_on_page = False
                continue
            if cols is None:
                continue
            cell = {k: _band_text(words, y0, y1, a, b) for k, (a, b) in cols.items()}
            if not any(cell.values()):
                continue
            m = ID_SEARCH.search(cell.get("id", "").replace(" ", ""))
            if m:
                e = {"id": m.group(0), "state_col": cell.get("state_col", ""), "district": cell.get("district", ""),
                     "disease": cell.get("disease", ""), "cases": _num(cell.get("cases")), "deaths": _num(cell.get("deaths")),
                     "start_date": parse_date(cell.get("start_date")), "report_date": parse_date(cell.get("report_date")),
                     "start_raw": cell.get("start_date", ""), "report_raw": cell.get("report_date", ""),
                     "status": cell.get("status", ""),
                     "section": "late" if (section == "current" and "report_date" not in cols) else section,
                     "note": cell.get("note", ""), "continued": 0,
                     "report_year": report_year, "report_week": report_week, "page": pno}
                entries.append(e)
            elif first_band_on_page and entries and any(cell.values()):
                prev = entries[-1]
                prev["continued"] += 1
                for k in ("note", "district", "disease", "status"):
                    if cell.get(k):
                        prev[k] = (prev[k] + " " + cell[k]).strip()
            first_band_on_page = False
    return entries


def page_payload(page):
    hs, vs = _rulings(page)
    words = [tuple(w[:5]) for w in page.get_text("words")]
    return words, hs, vs


def parse_report(pdf_path, report_year=None, report_week=None):
    import fitz
    with fitz.open(pdf_path) as d:
        pages = [page_payload(p) for p in d]
    return parse_pages(pages, report_year, report_week)


def stated_total(pdf_path):
    import fitz
    with fitz.open(pdf_path) as d:
        for p in d:
            m = re.search(r"(?is)reported\s+during\s+this\s+week\s*\(\s*n\s*=\s*(\d+)\s*\)", p.get_text())
            if m:
                return int(m.group(1))
    return None
