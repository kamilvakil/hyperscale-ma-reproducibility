"""Step 3b. LRMER load-weight sensitivity (Methods). Step 2 weights regions by start-year Cambium end-use load when it
forms the ex-Pacific Northwest benchmark and the dispersion statistic. This step repeats every base-mapping LRMER run
with load levelized over the same horizon and discount weights as the rate, and writes the differences."""
import itertools
import numpy as np, pandas as pd
from pathlib import Path
from config import RES
# Reuse step 2's inputs, mappings and helper functions: everything above its main loop.
_src = (Path(__file__).resolve().parent / "02_envelope.py").read_text()
ns = {}; exec(compile(_src[:_src.index("rows=[]")], "02_envelope_setup", "exec"), ns)
def regional_horizon(df, key, met, sc, start, n, r):
    d = df[df.scenario == sc]; out = {}; ld = {}
    for k, gd in d.groupby(key):
        s = gd.set_index("t").sort_index(); y = np.arange(start, start + n); wt = 1 / (1 + r) ** (y - start)
        out[k] = (np.interp(y, s.index, s[met].values) * wt).sum() / wt.sum()
        ld[k] = (np.interp(y, s.index, s.enduse_load.values) * wt).sum() / wt.sum()
    return pd.Series(out), pd.Series(ld)
rows = []
for lvl, df, key, base in [("GEA", ns["g"], "gea", ns["GEA"]), ("ReEDS", ns["rb"], "r", ns["RB"])]:
    ex = ["NorthernGrid_West"] if lvl == "GEA" else sorted(ns["rb"][ns["rb"].state.isin(ns["PNW"])].r.unique())
    for sc in ns["g"].scenario.unique():
        for met, n, start, r in itertools.product(["lrmer_co2_c", "lrmer_co2e"], [15, 20], [2025, 2026], [0, 0.03, 0.07]):
            usv = ns["natval"](met, sc, start, n, r)
            a = ns["stats"](*ns["regional"](df, key, met, sc, start, n, r), base, usv, ex)
            b = ns["stats"](*regional_horizon(df, key, met, sc, start, n, r), base, usv, ex)
            rows.append(dict(level=lvl, scenario=sc, gas="CO2e" if met.endswith("co2e") else "CO2", years=n, start=start, r=r,
                             pct_start=a["pct"], pct_horizon=b["pct"], z_start=a["z"], z_horizon=b["z"],
                             rest_start=a["rest_pct_like"], rest_horizon=b["rest_pct_like"], cv_start=a["cv"], cv_horizon=b["cv"]))
H = pd.DataFrame(rows); H.to_csv(RES / "lrmer_horizon_weight_check.csv", index=False)
print(f"{len(H)} runs; max |d pct| {(H.pct_horizon - H.pct_start).abs().max():.2e}; max |d z| {(H.z_horizon - H.z_start).abs().max():.4f}; "
      f"max |d rest| {(H.rest_horizon - H.rest_start).abs().max():.2f} pp")
