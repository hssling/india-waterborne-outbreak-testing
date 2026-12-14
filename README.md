# Was the water tested? Water sampling in India's waterborne outbreak investigations, 2022-2025

Code and derived outputs for a study by Siddalingaiah H S.

**Status:** v1.1.0, results release accompanying the study manuscript, with the author's check of 60 validation outbreaks (DEV-4).
The analysis plan (`docs/ANALYSIS_PLAN.md` v1.0) was frozen in v0.1.0 before any 2022-2025 outbreak note was coded; departures are logged in `docs/DEVIATIONS.md` (DEV-1 to DEV-4).

## Data

NCDC weekly outbreak reports of the Integrated Disease Surveillance Programme (public PDFs; URLs and SHA-256 hashes in data/pdf_manifest.csv; the PDFs themselves are not redistributed here).
Only code and aggregate outputs are kept here.

## Layout

| Folder | Content |
|---|---|
| `docs/` | Analysis plan and data notes |
| `src/` | Analysis code |
| `outputs/` | Aggregate results tables (no unit-level data) |
| `tests/` | Checks of the data build and of the results |

## Build order

`src/01_archive.py` (download and hash the weekly reports), `02_parse.py` (table fields and parse audit),
`03_outbreaks.py` (2022-2025 outbreak table, table fields only), `04_dev_sample.py` and `04b_dev_labels.py`
(2017-2021 development sample and labels), `05_dev_accuracy.py` (rule coder accuracy on development notes),
`06_code_all.py` (code every 2022-2025 outbreak), `07_validation_draw.py` and `07b_revalidation_draw.py` (validation samples),
`08_validate.py`, `08b_table_check.py` and `08c_confusion.py` (accuracy, table-field agreement, confusion matrices),
`09_author_workbook.py` (author check workbook), `10_analysis.py` (Q1-Q6 tables), `12_author_check.py` (DEV-4: author
check, rescored accuracy, Q3 with culture counted only where named) and `11_figures.py` (figures and supplement; run after 12).
Run with `PYTHONPATH=src`. Tests: `python -m pytest -q`.

## Licence

Code: MIT (`LICENSE`). Derived aggregate outputs: CC BY 4.0 (`LICENSE-DATA`).

## Citation

See `CITATION.cff`. Analysis plan v0.1.0 (pre-registration): https://doi.org/10.5281/zenodo.25157532. This results release (v1.1.0): https://doi.org/10.5281/zenodo.25198583. All versions: https://doi.org/10.5281/zenodo.25157531.
