# Input data manifest

The package does not redistribute third-party inputs. Download each file from its source, place it at the path shown under `data/raw/`, and check the SHA-256 checksum. These are the exact files used for the manuscript, accessed in December 2026.

| Path under `data/raw/` | Source | SHA-256 |
|---|---|---|
| `moesm6/ba_summary_central_total_output.csv` | Guidi et al. (2026) *Nat. Sustain.*, Source Data (Fig. 2), https://doi.org/10.1038/s41893-026-01985-7 | `c4cad7849d8d5c72dc6a56e70c5955027334f83814a1660826042adb1f3bffbd` |
| `moesm6/state_summary_central_total_output.csv` | as above | `d8579a0807b90f0139f8ed996341472e3a62ce7c34a3365bc0df19f430e61a7f` |
| `egrid/egrid2023_data_rev2.xlsx` | US EPA eGRID2023 revision 2 (released 12 June 2025), https://www.epa.gov/egrid/detailed-data | `895cd81dd8662406189ad8adf5a2578dcb362cdb5cff7cca81b10ee6bd2447c6` |
| `cambium/Cambium24_allScenarios_annual_gea.csv` | NREL Cambium 2024, all scenarios, annual, GEA regions, Scenario Viewer of the National Laboratory of the Rockies (formerly NREL), https://scenarioviewer.nlr.gov; unzip the download | `e5d83c6b31e78d343a6921953da79287928b804073c973ce92c1be909ab947c6` |
| `cambium/Cambium24_allScenarios_annual_balancingArea.csv` | NREL Cambium 2024, all scenarios, annual, balancing areas (133 ReEDS nodes) | `926e50bf575faf819f8006b4116e31f0a556cdf7ae87305513dbcf5dca2d6f7f` |
| `cambium/Cambium24_allScenarios_annual_national.csv` | NREL Cambium 2024, all scenarios, annual, national | `be0735183faf618394629e3e730c2ade2e8376aae1bd53033745559cabf4eda3` |
| `cambium/county_to_gea_mapping_cambium23.csv` | NREL Cambium GEA mappings and shapefiles (`gea_mappings_and_shapefiles.zip`) | `fdb2fd42650e24345e717d102e7f0e035099e8f012e8814d05b96a4b398cff87` |
| `oge/consumed_ef_2023_annual_us_units_bpat.csv` | Open Grid Emissions (Singularity Energy), data year 2023, BA annual consumed emission factors (US units); release v0.8.0 (2005–2025 early release; Miller, Rouille d'Orfeuil & Shi, 2026), https://doi.org/10.5281/zenodo.22052851, downloaded via https://singularity.energy/open-grid-emissions | `5443878d5f45929f05904de95706c3a8a7cfffabecfb34f727ae09118103d54e` |
| `oge/consumed_ef_2023_annual_us_units_ciso.csv` | as above | `99640eacbb085004b16320c631a4216a769616be1e45a138ee110cadef19abc3` |
| `oge/consumed_ef_2023_annual_us_units_erco.csv` | as above | `bb65a0f85abe69ff46ba47329a7f22b216dfea05c76f41621967f8ec2a8543fd` |
| `oge/consumed_ef_2023_annual_us_units_miso.csv` | as above | `3f8074f20d37dbd4e77fbd747f20589993980e51a5ad13bc2f94be43b5a3e5c0` |
| `oge/consumed_ef_2023_annual_us_units_nevp.csv` | as above | `aa0bd790761e9607af1cbbb87e12534e9e950b5d3a1edf4ce8bd7aa8f68401c9` |
| `oge/consumed_ef_2023_annual_us_units_pace.csv` | as above | `2a9d8b87b2b18263bd55b59140c593178933fb4b65f2a8f062a89c3fec604a4c` |
| `oge/consumed_ef_2023_annual_us_units_pacw.csv` | as above | `c540242d00e74598f904ce6ecc711a8be0c14f78851bb403eafd5b3447eace98` |
| `oge/consumed_ef_2023_annual_us_units_pjm.csv` | as above | `b924409219e750d776124a4e9f893f696e550d0c4d2c321b28d6770ca40b3721` |
| `oge/consumed_ef_2023_annual_us_units_swpp.csv` | as above | `a1f96f3f2c31f14cd6e220d9cea62f9dc9fcc4d784e710ae0d74b232329cff3d` |
| `oge/consumed_ef_2023_annual_us_units_tva.csv` | as above | `4a748ed0e68b577b94dc267d0f7be30c92fa3591dfdf8200e2a3fc2d60fa39e2` |
| `avert/avert_emission_rates_04-11-24_0.xlsx` | US EPA AVERT v4.3 avoided emission rates 2017–2023 (April 2024), https://www.epa.gov/system/files/documents/2024-04/avert_emission_rates_04-11-24_0.xlsx; regional 2023 fossil loads used as weights are from the AVERT User Manual v4.3, Table 7, https://www.epa.gov/system/files/documents/2024-04/avert-user-manual-v4.3.pdf (entered in src/03c_avert.py) | `79a6039a5a2f69e75ffbd8281aac1f9d2dfc538663ce48021a39f6d2295f385e` |

Check on Linux or macOS with `sha256sum -c data/CHECKSUMS.sha256` (from the package root), or on Windows PowerShell with `Get-FileHash <file> -Algorithm SHA256`.

Each input remains under its provider's terms. Upstream files can be revised; if a checksum differs, the published numbers may not reproduce exactly.
