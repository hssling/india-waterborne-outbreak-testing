"""Data for the two figures, kept separate from drawing so the plotted values can be tested."""
import numpy as np
import pandas as pd

from wot.analysis import POOLED

BANDS = ["0", "1", "2", "3-7", "8-30", "31-365"]


def band_label(b: str) -> str:
    """Display label for a delay band: ranges take an en dash, as in the manuscript."""
    return f"{b.replace('-', '\u2013')} d"


def fig1_data(t3: pd.DataFrame) -> pd.DataFrame:
    """One row per display State in alphabetical order (pooled row last): share sampled, Wilson interval, n label."""
    d = t3.copy()
    d["order"] = d.display_state.eq(POOLED).astype(int)
    d = d.sort_values(["order", "display_state"]).reset_index(drop=True)
    return pd.DataFrame({"display_state": d.display_state, "x": d.share_sampled, "lo": d.lo, "hi": d.hi,
                         "label": [f"n = {n}" for n in d.n], "n": d.n})


def fig2_data(coded: pd.DataFrame):
    """Share of waterborne outbreaks in each delay band by ID year (delays 0-365 days), and the median per year."""
    p = coded[coded.disease_class == "waterborne"].copy()
    p["d"] = pd.to_numeric(p.delay_days, errors="coerce")
    p = p[p.d.between(0, 365)]
    p["band"] = pd.cut(p.d, [-0.5, 0.5, 1.5, 2.5, 7.5, 30.5, 365.5], labels=BANDS)
    shares = pd.crosstab(p.id_year, p.band, normalize="index").reindex(columns=BANDS, fill_value=0.0)
    shares["n"] = p.groupby("id_year").size()
    med = p.groupby("id_year").d.median()
    return shares, med
