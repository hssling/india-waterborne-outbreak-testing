"""Phase 2 Task 6: Fig. 1 (water sampling by State) and Fig. 2 (reporting delay by ID year), and the supplement."""
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from wot.figs import BANDS, band_label, fig1_data, fig2_data  # noqa: E402
from wot.validate import DEFINITIONS  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
O = ROOT / "outputs"
D = ROOT / "data"
BLUE, GREY, INK = "#2a78d6", "#6b6b6b", "#222222"
RAMP = ["#dbe9f8", "#a9cbef", "#74a9e3", "#2a78d6", "#1d5aa8", "#123a70"]
os.environ.setdefault("SOURCE_DATE_EPOCH", "1796947200")
plt.rcParams.update({"font.family": "Arial", "font.size": 8, "axes.spines.top": False, "axes.spines.right": False})


def save(fig, name):
    fig.savefig(O / f"{name}.png", dpi=600, bbox_inches="tight")
    fig.savefig(O / f"{name}.tif", dpi=600, bbox_inches="tight", pil_kwargs={"compression": "tiff_lzw"})
    plt.close(fig)


def fig1():
    d = fig1_data(pd.read_csv(O / "table3.csv")).iloc[::-1].reset_index(drop=True)
    q = pd.read_csv(O / "q2_q4.csv").set_index("measure").loc["q1_sampled"]
    fig, ax = plt.subplots(figsize=(6.2, 6.4))
    y = range(len(d))
    ax.axvline(100 * q.share, color=GREY, lw=0.8, ls=(0, (3, 2)), zorder=1)
    ax.hlines(y, 100 * d.lo, 100 * d.hi, color=BLUE, lw=1.2, alpha=0.55, zorder=2)
    ax.scatter(100 * d.x, y, color=BLUE, s=22, zorder=3, edgecolors="white", linewidths=0.8)
    for yi, lab in zip(y, d.label):
        ax.text(105, yi, lab, va="center", fontsize=7, color=INK)
    ax.set_yticks(list(y), d.display_state)
    ax.set_xlim(-2.5, 102.5)
    ax.set_xticks(range(0, 101, 20))
    ax.set_xlabel("Waterborne outbreaks recording water sampling, % (95% CI)")
    ax.grid(axis="x", color="#e6e6e6", lw=0.6)
    ax.set_axisbelow(True)
    ax.text(100 * q.share + 1, len(d) - 0.4, f"All states {100 * q.share:.1f}%", fontsize=7, color=GREY, va="bottom")
    ax.set_ylim(-0.7, len(d) - 0.1)
    fig.tight_layout()
    save(fig, "fig1_state_sampling")


def fig2():
    shares, med = fig2_data(pd.read_csv(O / "outbreaks_coded.csv"))
    fig, ax = plt.subplots(figsize=(6.2, 2.6))
    years = list(shares.index)[::-1]
    for yi, yr in enumerate(years):
        left = 0.0
        for b, col in zip(BANDS, RAMP):
            w = 100 * shares.loc[yr, b]
            ax.barh(yi, w, left=left, color=col, edgecolor="white", linewidth=1, height=0.62)
            if w >= 6:
                ax.text(left + w / 2, yi, f"{w:.0f}", ha="center", va="center", fontsize=6.5,
                        color="white" if col in RAMP[3:] else INK)
            left += w
        ax.text(101.5, yi, f"n = {int(shares.loc[yr, 'n'])}; median {med[yr]:.0f} d", va="center", fontsize=7, color=INK)
    ax.set_yticks(range(len(years)), [str(y) for y in years])
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share of outbreaks, % (days from start of outbreak to report)")
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in RAMP]
    ax.legend(handles, [band_label(b) for b in BANDS], ncol=6, frameon=False, fontsize=7, loc="upper center",
              bbox_to_anchor=(0.5, 1.28), handlelength=1.2, columnspacing=1.0)
    fig.tight_layout()
    save(fig, "fig2_delay")


def supplement():
    dev = pd.read_csv(O / "dev_accuracy.csv").merge(pd.read_csv(O / "dev_accuracy_dev2.csv"), on="field",
                                                     suffixes=("_v0.1.0", "_after_DEV-2"))
    val = (pd.read_csv(O / "validation_accuracy.csv")
           .merge(pd.read_csv(O / "validation_agreement.csv"), on=["field", "n"])
           .merge(pd.read_csv(O / "validation_reader_accuracy.csv"), on="field"))
    c = pd.read_csv(O / "outbreaks_coded.csv")
    dedup = pd.DataFrame({"measure": ["outbreaks (ID year 2022-2025)", "appearances in reports", "outbreaks appearing once",
                                      "outbreaks appearing more than once", "multi-district outbreaks"],
                          "value": [len(c), int(c.n_appearances.sum()), int((c.n_appearances == 1).sum()),
                                    int((c.n_appearances > 1).sum()), int(c.multi_district.sum())]})
    dev_lines = (ROOT / "docs" / "DEVIATIONS.md").read_text(encoding="utf-8").splitlines()
    sheets = {
        "definitions": pd.DataFrame({"definitions": DEFINITIONS.splitlines()}),
        "development accuracy": dev,
        "validation accuracy": val,
        "revalidation (DEV-2)": pd.read_csv(O / "revalidation_accuracy.csv"),
        "table-field agreement": pd.read_csv(O / "validation_table_agreement.csv"),
        "missing weeks": pd.read_csv(ROOT / "data" / "week_coverage.csv"),
        "parse audit": pd.read_csv(O / "parse_audit.csv"),
        "de-duplication": dedup,
        "disease names": pd.read_csv(ROOT / "data" / "disease_review.csv"),
        "state-prefix mismatch": pd.read_csv(O / "state_prefix_mismatch.csv"),
        "Q2-Q4 measures": pd.read_csv(O / "q2_q4.csv"),
        "Q5 bivariate": pd.read_csv(O / "q5_bivariate.csv"),
        "Q5 GEE": pd.read_csv(O / "gee.csv"),
        "Q5 GEE sensitivity": pd.read_csv(O / "gee_sensitivity.csv"),
        "Q6 delay": pd.read_csv(O / "delay.csv"),
        "Q6 delays excluded": pd.read_csv(O / "delay_excluded.csv"),
        "confusion water_result": pd.read_csv(O / "validation_confusion_water_result.csv"),
        "confusion clinical_confirmed": pd.read_csv(O / "validation_confusion_clinical_confirmed.csv"),
        "confusion water_sampled": pd.read_csv(O / "validation_confusion_water_sampled.csv"),
        "confusion test_method": pd.read_csv(O / "validation_confusion_test_method.csv"),
        "confusion water_lab_type": pd.read_csv(O / "validation_confusion_water_lab_type.csv"),
        "Q4 by disease group": pd.read_csv(O / "q4_stratified.csv"),
        "disease group names": pd.read_csv(O / "disease_group_names.csv"),
        "Q5 GEE year categories": pd.read_csv(O / "gee_year_categorical.csv"),
        "Table 3 sensitivity": pd.read_csv(O / "table3_sensitivity.csv"),
        "author check": pd.read_csv(D / "author_check_marks.csv", keep_default_na=False).merge(
            pd.read_csv(D / "author_check_corrections.csv", keep_default_na=False), on="id", how="left"),
        "author check accuracy": pd.read_csv(O / "author_check_accuracy.csv"),
        "author reading culture": pd.read_csv(D / "author_reading_test_method.csv"),
        "Q3 strict culture": pd.read_csv(O / "q3_strict_sensitivity.csv"),
        "deviations": pd.DataFrame({"deviations log": dev_lines}),
    }
    with pd.ExcelWriter(O / "supplement.xlsx", engine="openpyxl") as w:
        for name, df in sheets.items():
            df.to_excel(w, sheet_name=name[:31], index=False)


if __name__ == "__main__":
    fig1()
    fig2()
    supplement()
