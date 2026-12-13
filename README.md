# Was the water tested? Water sampling in India's waterborne outbreak investigations, 2022-2025

Code and derived outputs for a study by Siddalingaiah H S.

**Status:** in preparation. The analysis plan is released here before any outcome is analysed; that
release carries a Zenodo DOI and serves as the pre-registration. Code and outputs follow in later releases.

## Data

NCDC weekly outbreak reports of the Integrated Disease Surveillance Programme (public PDFs; URLs and SHA-256 hashes in data/pdf_manifest.csv; the PDFs themselves are not redistributed here). Unit-level survey files are not redistributed; obtain them from the original provider.
Only code and aggregate outputs are kept here.

## Layout

| Folder | Content |
|---|---|
| `docs/` | Analysis plan and data notes |
| `src/` | Analysis code |
| `outputs/` | Aggregate results tables (no unit-level data) |
| `tests/` | Checks of the data build and of the results |

## Licence

Code: MIT (`LICENSE`). Derived aggregate outputs: CC BY 4.0 (`LICENSE-DATA`).

## Citation

See `CITATION.cff`. The DOI is added at the first release.
