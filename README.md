# Highly hazardous pesticides in India's pesticide register: a census against the FAO/WHO criteria

Code and derived outputs for a study by Siddalingaiah H S.

**Status:** version 1.0.0 (12 December 2026, doi 10.5281/zenodo.25126447) releases the code, classification tables, consumption shares and deviations log. The analysis plan was registered before the classification as version 0.1.0 (doi 10.5281/zenodo.25123229). Deviations (DEV-1 to DEV-4) are in `docs/DEVIATIONS.md`.

## Data

CIB&RC lists of registered and banned pesticides (study 24 census, Zenodo 10.5281/zenodo.25091533), WHO 2019 hazard classification, EU CLP Annex VI harmonised classifications, Stockholm, Rotterdam and Montreal lists, DPPQS pesticide-wise consumption, and PAN published lists (published documents). Unit-level survey files are not redistributed; obtain them from the original provider.
Only code and aggregate outputs are kept here.

## Layout

| Folder | Content |
|---|---|
| `docs/` | Analysis plan and data notes |
| `src/` | Analysis code |
| `outputs/` | Aggregate results: classification, status, consumption shares, PAN comparison, tables, figures, supplementary workbook |
| `data/` | Study 24 and 25 inputs (hashed), curated matches and aliases, convention lists, source register |
| `tests/` | Checks of the data build and of the results |

## Licence

Code: MIT (`LICENSE`). Derived aggregate outputs: CC BY 4.0 (`LICENSE-DATA`).

## Citation

See `CITATION.cff`. The concept DOI 10.5281/zenodo.25123228 resolves to the latest version.
