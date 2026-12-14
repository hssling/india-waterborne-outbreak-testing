from pathlib import Path

import pandas as pd
import pytest
from openpyxl import load_workbook

from wot.figs import BANDS, fig1_data, fig2_data

ROOT = Path(__file__).resolve().parents[1]
O = ROOT / "outputs"
pytestmark = pytest.mark.skipif(not (O / "table3.csv").exists(), reason="analysis not run yet")


def test_fig1_points_are_table3_shares_with_n_labels():
    t3 = pd.read_csv(O / "table3.csv")
    d = fig1_data(t3)
    assert len(d) == len(t3)
    m = d.merge(t3, on="display_state")
    assert (m.x == m.share_sampled).all() and (m.lo_x == m.lo_y).all()
    assert all(lab == f"n = {n}" for lab, n in zip(m.label, m.n_y))
    assert d.display_state.iloc[-1].startswith("Pooled")  # alphabetical, pooled row last


def test_fig2_bands_sum_to_one_and_medians_match_delay_table():
    c = pd.read_csv(O / "outbreaks_coded.csv")
    shares, med = fig2_data(c)
    assert (shares[BANDS].sum(axis=1).round(9) == 1).all()
    d = pd.read_csv(O / "delay.csv")
    d = d[d.dimension == "id_year"].set_index("level")["median"]
    for y, v in med.items():
        assert v == d.loc[str(y)] if str(y) in d.index else v == d.loc[y]


@pytest.mark.skipif(not (O / "supplement.xlsx").exists(), reason="supplement not built yet")
def test_supplement_sheets():
    wb = load_workbook(O / "supplement.xlsx", read_only=True)
    need = {"definitions", "development accuracy", "validation accuracy", "missing weeks", "parse audit",
            "de-duplication", "disease names", "state-prefix mismatch", "deviations", "confusion water_result",
            "confusion clinical_confirmed", "Q4 by disease group", "disease group names", "Q5 GEE year categories",
            "Table 3 sensitivity", "author check", "author check accuracy", "author reading culture",
            "Q3 strict culture"}
    assert need <= set(wb.sheetnames)


@pytest.mark.skipif(not (O / "fig1_state_sampling.png").exists(), reason="figures not drawn yet")
def test_figure_files_exist():
    for n in ("fig1_state_sampling", "fig2_delay"):
        assert (O / f"{n}.png").exists() and (O / f"{n}.tif").exists()


def test_band_labels_use_en_dashes_for_ranges():
    from wot.figs import band_label
    assert [band_label(b) for b in BANDS] == ["0 d", "1 d", "2 d", "3–7 d", "8–30 d", "31–365 d"]
