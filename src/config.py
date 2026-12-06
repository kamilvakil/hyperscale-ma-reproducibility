"""Paths shared by every pipeline step. All paths are relative to the package root."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"          # third-party inputs (see data/MANIFEST.md)
INT = ROOT / "data" / "interim"      # pickles written by 00_prepare_inputs.py
RES = ROOT / "results"               # tables and CSVs behind every number
FIG = ROOT / "figures"               # Fig. 1 and Fig. 2 (PDF, SVG, PNG)
MS = ROOT / "manuscript"             # Extended Data Table 1, source-data workbook
STYLE = ROOT / "src" / "publication.mplstyle"
LB_PER_MWH_TO_G_PER_KWH = 0.45359237
for p in (INT, RES, FIG, MS):
    p.mkdir(parents=True, exist_ok=True)
