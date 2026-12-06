"""Step 0. Read the raw eGRID2023 workbook and Cambium 2024 CSVs once and cache them as pickles."""
import csv
import pandas as pd
from config import RAW, INT

def load_cambium(path):
    rows = list(csv.reader(open(path)))
    cols = rows[5]
    df = pd.DataFrame(rows[6:], columns=cols)
    for c in cols:
        if c not in ("scenario", "r", "state", "gea", "interconnect", "country"):
            df[c] = pd.to_numeric(df[c], errors="coerce")
    df["t"] = df["t"].astype(int)
    return df

egrid = RAW / "egrid" / "egrid2023_data_rev2.xlsx"
for sheet, name in [("BA23", "ba"), ("US23", "us"), ("SRL23", "srl"), ("PLNT23", "pl")]:
    pd.read_excel(egrid, sheet, header=1).to_pickle(INT / f"{name}.pkl")
load_cambium(RAW / "cambium" / "Cambium24_allScenarios_annual_gea.csv").to_pickle(INT / "cam.pkl")
load_cambium(RAW / "cambium" / "Cambium24_allScenarios_annual_balancingArea.csv").to_pickle(INT / "camba.pkl")
load_cambium(RAW / "cambium" / "Cambium24_allScenarios_annual_national.csv").to_pickle(INT / "camnat.pkl")
print("inputs cached in", INT)
