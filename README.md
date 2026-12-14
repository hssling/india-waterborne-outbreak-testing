# Was the water tested? Water sampling in India's waterborne outbreak investigations, 2022-2025

Code and derived outputs for a study by Siddalingaiah H S.

**Status:** v1.0.0, results release for the manuscript submitted to Transactions of the Royal Society of Tropical Medicine and Hygiene.
The analysis plan (`docs/ANALYSIS_PLAN.md` v1.0) was frozen in v0.1.0 before any 2022-2025 outbreak note was coded; departures are logged in `docs/DEVIATIONS.md` (DEV-1 to DEV-3).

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
(2017-2021 development sample and labels), `05_dev_accuracy.py` (rule coder accuracy on development notes).
Run with `PYTHONPATH=src`. Tests: `python -m pytest -q`.

## Licence

Code: MIT (`LICENSE`). Derived aggregate outputs: CC BY 4.0 (`LICENSE-DATA`).

## Citation

See `CITATION.cff`. Analysis plan v0.1.0 (pre-registration): https://doi.org/10.5281/zenodo.25157532. All versions, including this results release: https://doi.org/10.5281/zenodo.25157531.
