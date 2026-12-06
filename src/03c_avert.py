"""Step 3c. Observation-based marginal cross-check with EPA AVERT 2023 avoided emission rates.
AVERT's Uniform EE rates describe a load change that is constant in every hour, the closest published analogue to
near-flat hyperscale load. Rates are statistical dispatch estimates built from 2023 hourly CEMS data for fossil units."""
import numpy as np, pandas as pd
from config import RAW, RES
x = pd.read_excel(RAW / "avert" / "avert_emission_rates_04-11-24_0.xlsx", sheet_name="2023", header=None)
assert str(x.iloc[17, 8]).strip() == "Uniform EE" and str(x.iloc[18, 0]).strip() == "California"
cats = {str(x.iloc[17, j]).strip(): j for j in range(1, 9)}
reg = x.iloc[18:32, 0].astype(str).str.strip().values
# 2023 regional fossil loads (GWh), AVERT User Manual v4.3 (April 2024), Table 7: the weights EPA uses for its national rates
FL = pd.Series({'California': 81566, 'Carolinas': 96980, 'Central': 144949, 'Florida': 189241, 'Mid-Atlantic': 467577, 'Midwest': 466291,
                'New England': 49092, 'New York': 63511, 'Northwest': 119831, 'Rocky Mountains': 51394, 'Southeast': 172132,
                'Southwest': 83235, 'Tennessee': 76192, 'Texas': 271173})
# BA -> AVERT region, following EIA-930 regions (AVERT User Manual v4.3, Appendix B)
BASE = {'PJM': 'Mid-Atlantic', 'MISO': 'Midwest', 'SWPP': 'Central', 'PACW': 'Northwest', 'BPAT': 'Northwest', 'ERCO': 'Texas',
        'TVA': 'Tennessee', 'SRP': 'Southwest', 'DUK': 'Carolinas', 'GCPD': 'Northwest', 'SOCO': 'Southeast', 'NEVP': 'Northwest',
        'SCEG': 'Carolinas', 'PACE': 'Northwest', 'WACM': 'Rocky Mountains', 'AZPS': 'Southwest', 'PNM': 'Southwest',
        'DOPD': 'Northwest', 'CISO': 'California', 'NYIS': 'New York', 'PSEI': 'Northwest', 'PSCO': 'Rocky Mountains', 'PGE': 'Northwest'}
ALT = {"base": {}, "PACE -> Rocky Mountains": {"PACE": "Rocky Mountains"}, "NEVP -> Southwest": {"NEVP": "Southwest"},
       "PACE -> Rocky Mountains, NEVP -> Southwest": {"PACE": "Rocky Mountains", "NEVP": "Southwest"}}
PNW = ['PACW', 'BPAT', 'GCPD', 'DOPD', 'PSEI', 'PGE']
W = pd.read_csv(RAW / "moesm6" / "ba_summary_central_total_output.csv").set_index("region_B_1").electricity_twh
assert set(BASE) == set(W.index)
rows = []
for cat in ["Uniform EE", "Portfolio EE", "Onshore Wind", "Utility PV"]:
    r = pd.Series(x.iloc[18:32, cats[cat]].astype(float).values, index=reg)
    nat_pub = float(x.iloc[6, cats[cat]]); nat = np.average(r[FL.index], weights=FL)
    sd = np.sqrt(np.average((r[FL.index] - nat_pub) ** 2, weights=FL))
    ex = FL.index.drop("Northwest"); usx = np.average(r[ex], weights=FL[ex])
    for lab, alt in ALT.items():
        m = dict(BASE, **alt); v = pd.Series({b: r[m[b]] for b in W.index}); hdc = np.average(v, weights=W)
        rest = np.average(v.drop(PNW), weights=W.drop(PNW)); pnw = np.average(v[PNW], weights=W[PNW])
        rows.append(dict(category=cat, mapping=lab, national_published=nat_pub, national_recomputed=nat, hdc=hdc,
                         pct=100 * (hdc / nat_pub - 1), z=(hdc - nat_pub) / sd, cv=100 * sd / nat_pub, pnw_pct=100 * (pnw / nat_pub - 1),
                         rest=rest, us_exNW=usx, rest_pct_like=100 * (rest / usx - 1),
                         share=100 * W[v > nat_pub].sum() / W.sum(), share10=100 * W[v > 1.1 * nat_pub].sum() / W.sum()))
A = pd.DataFrame(rows); A.to_csv(RES / "avert_check.csv", index=False)
u = A[A.category == "Uniform EE"]
print(f"AVERT Uniform EE: HDC vs national {u.pct.min():+.2f}% to {u.pct.max():+.2f}%; z {u.z.min():+.3f} to {u.z.max():+.3f}; "
      f"PNW {u.pnw_pct.iloc[0]:+.1f}%; rest vs ex-NW {u.rest_pct_like.min():+.2f}% to {u.rest_pct_like.max():+.2f}%; "
      f"national recomputed {u.national_recomputed.iloc[0]:.2f} vs published {u.national_published.iloc[0]:.2f}")
print(A.groupby("category")[["pct", "z"]].agg(["min", "max"]).round(2).to_string())
