"""Step 3. Node-mapping sensitivity for the four largest states (Cambium MidCase 2025, 133 ReEDS nodes).
Writes results/node_mapping_sensitivity.csv (Extended Data Table 1 Part C; open diamonds in Fig. 1b)."""
import pandas as pd, numpy as np
from config import RAW, INT, RES
st = pd.read_csv(RAW / "moesm6" / "state_summary_central_total_output.csv").set_index("STUSPS")
w = st.electricity_twh
rb = pd.read_pickle(INT / "camba.pkl"); nat = pd.read_pickle(INT / "camnat.pkl")
RB = {'VA':'p99','OH':'p112','PA':'z122','IL':'p80','IA':'p70','NE':'p41','OK':'p51','TX':'p63','AL':'p89','TN':'p92',
      'GA':'p94','SC':'p96','NC':'p97','NV':'p13','UT':'p25','WY':'p24','NM':'p31','CA':'p9','CO':'p33','NY':'p127',
      'AZ':'p28','OR':'p5','WA':'p4'}
q = rb[(rb.scenario == "MidCase") & (rb.t == 2025)].set_index("r")
n = nat[(nat.scenario == "MidCase") & (nat.t == 2025)].iloc[0]
pnw_nodes = sorted(rb[rb.state.isin(["OR", "WA"])].r.unique())

def run(mp, met):
    rt, ld = q[met], q.enduse_load
    v = pd.Series({s: rt[mp[s]] for s in w.index}); usv = n[met]
    keep = [k for k in rt.index if k not in pnw_nodes]
    usx = np.average(rt[keep], weights=ld[keep])
    rest = np.average(v.drop(["OR", "WA"]), weights=w.drop(["OR", "WA"]))
    return 100 * (np.average(v, weights=w) / usv - 1), 100 * (rest / usx - 1)

rows = []
for lab, alt in [("Base (VA p99, OH p112, OR p5, WA p4)", {}), ("VA → p100", {"VA": "p100"}), ("VA → p118", {"VA": "p118"}),
                 ("VA → p124", {"VA": "p124"}), ("OH → p111", {"OH": "p111"}), ("OH → p113", {"OH": "p113"}),
                 ("OR → p6", {"OR": "p6"}), ("OR → p7", {"OR": "p7"}), ("WA → p1", {"WA": "p1"}),
                 ("WA → p2", {"WA": "p2"}), ("WA → p3", {"WA": "p3"})]:
    a = run(dict(RB, **alt), "aer_load_co2_c"); s = run(dict(RB, **alt), "srmer_co2_c")
    rows.append((lab, *a, *s))
pd.DataFrame(rows, columns=["mapping", "aer_pct", "aer_rest", "srmer_pct", "srmer_rest"]).to_csv(RES / "node_mapping_sensitivity.csv", index=False)
print(pd.DataFrame(rows).round(2).to_string(index=False))
