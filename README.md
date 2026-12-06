# Reproducibility package: "The below-average carbon intensity of US hyperscale data centres is largely a Pacific Northwest effect"

Matters Arising on Guidi, G. et al. Assessing the carbon emissions and energy consumption of US hyperscale data centres. *Nature Sustainability* (2026), https://doi.org/10.1038/s41893-026-01985-7

Author: Mohd Kamil Vakil (ORCID 0000-0001-6504-3296)
Version: 1.0.1 (December 2026)

## What this package does

The pipeline holds Guidi et al.'s published central balancing-authority (BA) and state loads fixed (u = 0.58, 81.76 TWh). It then re-evaluates the hyperscale-weighted CO₂ intensity under:

- eGRID2023 total-output rates (reproducing the published BA rates to floating-point precision);
- Open Grid Emissions 2023 consumption-based rates (release v0.8.0);
- NREL Cambium 2024 average, short-run marginal (SRMER) and long-run marginal (LRMER) rates, at 18-region and 133-node resolution, across all 8 scenarios, CO₂ and CO₂e, several levelization settings and alternative state-to-node mappings (3,672 specifications).
- EPA AVERT 2023 avoided emission rates, an observation-based marginal estimate, for a constant (flat) load change and three other load profiles.

It writes every number, figure and table in the manuscript.

## Quick start

```
pip install -r requirements.txt
# place the input files listed in data/MANIFEST.md under data/raw/ and check their checksums
python run_all.py
```

The full run takes about 12 minutes on a laptop; steps 02 and 03b account for most of it. Open `verification/independent_check.xlsx` in Excel or LibreOffice after the run: its formulas are computed on opening, and the sheet `Check` should read "all match". Tested with Python 3.13 on Linux.

## Pipeline

| Step | Script | Writes |
|---|---|---|
| 0 | `src/00_prepare_inputs.py` | `data/interim/*.pkl` (cached eGRID sheets and Cambium tables) |
| 1 | `src/01_frameworks.py` | `results/table_frameworks.csv`, `results/ed_table1_ba.csv` (BA-level rates; Source Data sheet Fig2b), `results/lrmer_grid_96runs.csv` (superseded two-scenario cross-check, kept for transparency) |
| 2 | `src/02_envelope.py` | `results/envelope_all.csv` (3,672 specifications), `results/v2_consts.json` (ex-Pacific Northwest benchmarks, eGRID dispersion) |
| 3 | `src/03_node_sensitivity.py` | `results/node_mapping_sensitivity.csv` (Extended Data Table 1 Part C) |
| 3b | `src/03b_horizon_weights.py` | `results/lrmer_horizon_weight_check.csv` (LRMER statistics with load levelized over the horizon; Methods) |
| 3c | `src/03c_avert.py` | `results/avert_check.csv` (EPA AVERT 2023 observation-based marginal cross-check; Extended Data Table 1 Parts A and D) |
| 4 | `src/04_figures.py` | `figures/fig1.*`, `figures/fig2.*` (PDF, SVG, 600 dpi PNG), `results/fig2a_nodes.csv` |
| 5 | `src/05_tables.py` | `manuscript/extended_data_table1.md`, `manuscript/source_data_figures.xlsx` (sheets Fig1a, Fig1b, Fig2a, Fig2b, EDTable1_A, EDTable1_B, EDTable1_C, EDTable1_D), `results/manuscript_numbers_trace.csv` |
| 6 (optional) | `src/06_typeset_docx.py` | Nature-style Word file from a manuscript markdown source |
| 7 | `src/07_independent_check.py` | `verification/independent_check.xlsx`: headline numbers rebuilt with live Excel formulas from the raw inputs, independently of steps 1–5, with a column comparing each to the pipeline value |

`results/manuscript_numbers_trace.csv` maps each number in the manuscript's main text and Methods to its file and filter. Inventory figures quoted from Guidi et al. are marked as quoted, not recomputed.

## Outputs included in this deposit

`results/`, `figures/`, `manuscript/` and `verification/` hold the outputs of the run used for the submitted manuscript. To confirm that a rerun reproduces them, run `sha256sum -c results/CHECKSUMS.sha256` from the package root after `run_all.py` finishes. Python and library versions can change the CSVs at the last floating-point digit; any such difference does not affect a reported value. Figures are not checksummed: PDF, SVG and PNG files embed metadata (timestamps, library versions, element IDs) that changes between runs. The rendered PNGs of v1.0.0 and v1.0.1 are identical pixel for pixel.

## Key conventions

- Unit conversion: lb MWh⁻¹ × 0.45359237 = g kWh⁻¹.
- eGRID and OGE CO₂ are both biomass-adjusted. eGRID reports biogenic CO₂ separately (field `BIOCO2`).
- The ex-Pacific Northwest eGRID benchmark is CO₂ divided by net generation over all plants with positive generation outside Oregon and Washington (356.0 g kWh⁻¹).
- Dispersion: the "regional standard deviation" is the load- or generation-weighted root-mean-square deviation of regional rates about the national rate; the coefficient of variation divides it by the national rate.
- LRMER spatial statistics weight regions by start-year end-use load; step 3b repeats them with load levelized over the horizon.
- AVERT: 2023 avoided CO₂ rates (Uniform EE = a load change constant in every hour) for 14 regions; BAs map to regions as in EIA-930; the national benchmark is EPA's fossil-load-weighted rate. AVERT treats only fossil units as marginal.
- Cambium rates are end-use. LRMERs are interpolated linearly between modelled years and levelized with weights (1 + r)^−(t − t0) against the national series levelized identically.
- States map to Cambium regions and nodes through NREL's county file (`county_to_gea_mapping_cambium23.csv`). Each state's load goes to the node of its principal hyperscale county; alternative nodes are tested for 17 states (Extended Data Table 1). Pennsylvania's node `p122` in the county file is named `z122` in the Cambium 2024 files. Facility coordinates are restricted under Guidi et al.'s data-use agreement and are not used.
- Cambium `aer_load` rates trace inter-nodal flows; they are modelled 2025 values, so only relative gaps are compared with eGRID2023.

## Licences

Code (`src/`, `run_all.py`): MIT License (see `LICENSE`). Derived results, figures and tables: CC BY 4.0. Third-party inputs are not redistributed; they remain under their providers' terms (see `data/MANIFEST.md`).

## AI assistance

Code drafting, data cross-checking and language editing were assisted by Anthropic's Claude. The author verified the work by reproducing the published BA rates to floating-point precision and by re-running the full pipeline from raw inputs in a clean directory.

## Versions and archive

- v1.0.1 (this release): adds the EPA AVERT 2023 observation-based marginal check (step 3c), the LRMER horizon-weighting check (step 3b), the independent recomputation workbook (step 7) and a complete numbers trace. No result reported in v1.0.0 changes.
- v1.0.0: archived on Zenodo, https://doi.org/10.5281/zenodo.24887322.
- Source repository: https://github.com/kamilvakil/hyperscale-ma-reproducibility

## Citation

See `CITATION.cff`. The archived version 1.0.0 has the DOI https://doi.org/10.5281/zenodo.24887322.
