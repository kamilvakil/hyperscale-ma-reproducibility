"""Step 5. Extended Data Table 1 (markdown), source-data workbook (sheets Fig1a, Fig1b, Fig2a, Fig2b, EDTable1_A, EDTable1_B, EDTable1_C, EDTable1_D)
and the manuscript numbers trace."""
import json
import pandas as pd
from config import RES, MS, RAW
E = pd.read_csv(RES / "envelope_all.csv"); R = pd.read_csv(RES / "table_frameworks.csv")
K = json.load(open(RES / "v2_consts.json")); Nm = pd.read_csv(RES / "node_mapping_sensitivity.csv")
F = pd.read_csv(RES / "fig2a_nodes.csv", index_col=0); BA = pd.read_csv(RES / "ed_table1_ba.csv", index_col=0)
mn = lambda x: f"{x:+.2f}".replace("-", "−"); m1 = lambda x: f"{x:+.1f}".replace("-", "−")
ref = (E.scenario == "MidCase") & (E.mapping == "base") & ((E.metric != "LRMER") | ((E.years == 20) & (E.start == 2025) & (E.r == 0)))
b = E[ref]
# shares use full-precision MOESM6 loads (ed_table1_ba.csv rounds TWh to three decimals for display)
TWH = pd.read_csv(RAW / "moesm6" / "ba_summary_central_total_output.csv").set_index("region_B_1").electricity_twh.reindex(BA.index)
T = TWH.sum(); us0 = R.iloc[0].us
def share10(rates): return 100 * TWH[rates > 1.1 * us0].sum() / T
oge_rate = BA.OGE_consumed.fillna(BA.eGRID_TO)
s10 = {0: share10(BA.eGRID_TO), 1: share10(oge_rate), 2: share10(oge_rate.where(~BA.index.isin(["GCPD", "DOPD"]), BA.loc["BPAT", "OGE_consumed"]))}
rest_eg = 100 * (K["egrid_rest"] / K["egrid_us_exPNW_plants"] - 1); rest_oge = 100 * (K["oge_rest"] / K["egrid_us_exPNW_plants"] - 1)
L = ["## Extended Data Table 1 | Accounting basis, spatial resolution, mapping and scenario sensitivity of the HDC-weighted carbon intensity (central loads of Guidi et al., 81.76 TWh)", "",
     "**Part A. Reference specifications**", "",
     "| Basis | Resolution | Gas | HDC (g kWh⁻¹) | National (g kWh⁻¹) | All load Δ (%) | z | PNW Δ vs national (%) | Rest Δ vs ex-PNW (%) | Load > national (%) | Load > 1.1× national (%) | Regional CV (%) |",
     "|---|---|---|---|---|---|---|---|---|---|---|---|",
     f"| eGRID2023 total-output (published) | BA | CO₂ | 314.0 | 348.0 | −9.78 | {mn(K['egrid_z'])} | −71.5 | {m1(rest_eg)} | {R.iloc[0].share_above:.1f} | {s10[0]:.1f} | {K['egrid_cv']:.1f} |"]
for i, lab in [(1, "OGE 2023 consumption, PUDs at 0"), (2, "OGE 2023 consumption, PUDs at BPAT")]:
    r = R.iloc[i]
    L.append(f"| {lab} | BA | CO₂ | {r.hdc:.1f} | 348.0 | {mn(r.pct)} | – | {m1(r.pnw_pct)} | {m1(rest_oge)} | {r.share_above:.1f} | {s10[i]:.1f} | – |")
for _, r in b.iterrows():
    L.append(f"| Cambium 2024 MidCase {r.metric}{' 20-yr, r = 0' if r.metric == 'LRMER' else ' 2025'} | {'18 regions' if r.level == 'GEA' else '133 nodes'} | {r.gas.replace('CO2', 'CO₂')} | {r.hdc:.1f} | {r.us:.1f} | {mn(r.pct)} | {mn(r.z)} | {m1(r.pnw_pct)} | {m1(r.rest_pct_like)} | {r.share:.1f} | {r.share10:.1f} | {r.cv:.1f} |")
nb = R.iloc[10]
AV = pd.read_csv(RES / "avert_check.csv"); av = AV[(AV.category == "Uniform EE") & (AV.mapping == "base")].iloc[0]
L.append(f"| EPA AVERT 2023 avoided rate, Uniform EE (observation-based, flat load) | 14 AVERT regions | CO₂ | {av.hdc * 0.45359237:.1f} | {av.national_published * 0.45359237:.1f} | {mn(av.pct)} | {mn(av.z)} | {m1(av.pnw_pct)} | {m1(av.rest_pct_like)} | {av.share:.1f} | {av.share10:.1f} | {av.cv:.1f} |")
L.append(f"| eGRID2023 non-baseload (not a marginal rate) | BA | CO₂ | {nb.hdc:.1f} | {nb.us:.1f} | {mn(nb.pct)} | – | {m1(nb.pnw_pct)} | – | {nb.share_above:.1f} | – | – |")
L += ["", "**Part B. Envelope across Cambium scenarios, gases, levelization and mappings**", "",
      "| Metric | Resolution | Scenario | Runs | All load Δ (%) | z | Rest Δ vs ex-PNW (%) | Load > national (%) |", "|---|---|---|---|---|---|---|---|"]
for (m, lv, sc), g in E.groupby(["metric", "level", "scenario"]):
    L.append(f"| {m} | {'18 regions' if lv == 'GEA' else '133 nodes'} | {sc} | {len(g)} | {mn(g.pct.min())} to {mn(g.pct.max())} | {mn(g.z.min())} to {mn(g.z.max())} | {m1(g.rest_pct_like.min())} to {m1(g.rest_pct_like.max())} | {g.share.min():.1f}–{g.share.max():.1f} |")
for m, g in E.groupby("metric"):
    L.append(f"| **{m} all** | both | all | {len(g)} | {mn(g.pct.min())} to {mn(g.pct.max())} | {mn(g.z.min())} to {mn(g.z.max())} | {m1(g.rest_pct_like.min())} to {m1(g.rest_pct_like.max())} | {g.share.min():.1f}–{g.share.max():.1f} |")
L += ["", "**Part C. Node-mapping sensitivity for the four largest states (Cambium MidCase 2025, 133 nodes)**", "",
      "| Mapping | AER all load Δ (%) | AER rest Δ vs ex-PNW (%) | SRMER all load Δ (%) | SRMER rest Δ vs ex-PNW (%) |", "|---|---|---|---|---|"]
for _, r in Nm.iterrows():
    L.append(f"| {r.mapping} | {mn(r.aer_pct)} | {m1(r.aer_rest)} | {mn(r.srmer_pct)} | {m1(r.srmer_rest)} |")
L += ["", "**Part D. Observation-based marginal rates: EPA AVERT 2023 avoided CO₂ rates by load profile and region assignment**", "",
      "| AVERT profile | Runs | All load Δ (%) | z | PNW Δ vs national (%) | Rest Δ vs national excl. Northwest (%) |", "|---|---|---|---|---|---|"]
for cat, g in AV.groupby("category", sort=False):
    L.append(f"| {cat} | {len(g)} | {mn(g.pct.min())} to {mn(g.pct.max())} | {mn(g.z.min())} to {mn(g.z.max())} | {m1(g.pnw_pct.min()) if round(g.pnw_pct.min(), 1) == round(g.pnw_pct.max(), 1) else m1(g.pnw_pct.min()) + " to " + m1(g.pnw_pct.max())} | {m1(g.rest_pct_like.min())} to {m1(g.rest_pct_like.max())} |")
L += ["", "Δ, percentage difference from the benchmark; z, the same difference divided by the regional standard deviation (weighted by BA net generation for eGRID, by end-use load for Cambium). PNW, Oregon and Washington (16.7% of load). Ex-PNW benchmark: eGRID plants outside Oregon and Washington (356.0 g kWh⁻¹) for eGRID and OGE rows; Cambium national load-weighted rate excluding Pacific Northwest regions or nodes for Cambium rows. CV, coefficient of variation of regional rates about the national value, with the same weights. LRMER grid: CO₂ or CO₂e; 15 or 20 years; start 2025 or 2026; r = 0, 3 or 7%. eGRID and OGE share above 1.1× national: MISO, SWPP, PACE, WACM and AZPS in both. Envelope mappings vary Texas, Iowa, Nevada, New Mexico, Illinois, Wyoming, South Carolina, Utah, Nebraska, Oklahoma, California, Alabama and North Carolina; Part C varies Virginia, Ohio, Oregon and Washington. eGRID non-baseload rates exclude nuclear and most renewables by construction and are not marginal rates; selective NWPP substitution for Grant and Douglas (+0.21%) and subregion-level non-baseload rates (+8.4% to +9.3%) are listed for completeness only. BA-level inputs are in Source Data (sheet Fig2b). AVERT rows: 2023 avoided CO₂ rates (lb MWh⁻¹ × 0.45359237) from EPA AVERT v4.3; national benchmark is EPA's fossil-load-weighted national rate, and the dispersion and ex-Northwest benchmark use the same 2023 regional fossil loads (AVERT User Manual v4.3, Table 7). BAs map to AVERT regions as in EIA-930; runs vary PACE (Northwest or Rocky Mountains) and NEVP (Northwest or Southwest). AVERT assumes fossil units respond to load changes, so it cannot represent hydro on the margin."]
(MS / "extended_data_table1.md").write_text("\n".join(L), encoding="utf-8")
# ---- Source data workbook: one sheet per panel, numeric cells only ----
lab = {("GEA","AER"):"Cambium AER 2025 (region)",("ReEDS","AER"):"Cambium AER 2025 (node)",("GEA","SRMER"):"Cambium SRMER 2025 (region)",
       ("ReEDS","SRMER"):"Cambium SRMER 2025 (node)",("GEA","LRMER"):"Cambium LRMER 20-yr (region)",("ReEDS","LRMER"):"Cambium LRMER 20-yr (node)"}
f1a = [dict(row="eGRID total-output (published, BA)", all_load_pct=R.iloc[0].pct, pnw_vs_national_pct=R.iloc[0].pnw_pct, rest_vs_exPNW_pct=rest_eg),
       dict(row="OGE consumption-based 2023 (BA), PUDs at BPAT", all_load_pct=R.iloc[2].pct, pnw_vs_national_pct=R.iloc[2].pnw_pct, rest_vs_exPNW_pct=rest_oge)]
for (lv, met), name in lab.items():
    r = b[(b.level == lv) & (b.metric == met) & (b.gas == "CO2")].iloc[0]
    f1a.append(dict(row=name, all_load_pct=r.pct, pnw_vs_national_pct=r.pnw_pct, rest_vs_exPNW_pct=r.rest_pct_like))
f1a = pd.DataFrame(f1a)
f1b_ref = pd.DataFrame([dict(series="eGRID published", level="BA", metric="eGRID total-output", pct=R.iloc[0].pct),
                        dict(series="OGE, PUDs at 0", level="BA", metric="OGE consumed", pct=R.iloc[1].pct),
                        dict(series="OGE, PUDs at BPAT", level="BA", metric="OGE consumed", pct=R.iloc[2].pct)])
f1b_env = E.assign(series="Cambium envelope")
f1b_alt = Nm[Nm.mapping.str.startswith(("VA", "OH"))].rename(columns={"aer_pct": "pct"})[["mapping", "pct"]].assign(series="Alternative VA/OH node", level="ReEDS", metric="AER")
f1b = pd.concat([f1b_ref, f1b_env, f1b_alt], ignore_index=True)
partA = pd.concat([pd.DataFrame([dict(basis="eGRID2023 total-output (published)", resolution="BA", gas="CO2", hdc=R.iloc[0].hdc, us=R.iloc[0].us, pct=R.iloc[0].pct, z=K["egrid_z"], pnw_pct=R.iloc[0].pnw_pct, rest_pct_like=rest_eg, share=R.iloc[0].share_above, share10=s10[0], cv=K["egrid_cv"])]),
                   pd.DataFrame([dict(basis=R.iloc[i].framework, resolution="BA", gas="CO2", hdc=R.iloc[i].hdc, us=R.iloc[i].us, pct=R.iloc[i].pct, pnw_pct=R.iloc[i].pnw_pct, rest_pct_like=rest_oge, share=R.iloc[i].share_above, share10=s10[i]) for i in (1, 2)]),
                   b.assign(basis=lambda d: "Cambium 2024 MidCase " + d.metric, resolution=lambda d: d.level.map({"GEA": "18 regions", "ReEDS": "133 nodes"}))[["basis","resolution","gas","years","r","hdc","us","pct","z","pnw_pct","rest_pct_like","share","share10","cv"]],
                   pd.DataFrame([dict(basis="EPA AVERT 2023 Uniform EE (observation-based)", resolution="14 AVERT regions", gas="CO2", hdc=av.hdc * 0.45359237, us=av.national_published * 0.45359237, pct=av.pct, z=av.z, pnw_pct=av.pnw_pct, rest_pct_like=av.rest_pct_like, share=av.share, share10=av.share10, cv=av.cv)]),
                   pd.DataFrame([dict(basis="eGRID2023 non-baseload (not a marginal rate)", resolution="BA", gas="CO2", hdc=nb.hdc, us=nb.us, pct=nb.pct, pnw_pct=nb.pnw_pct, share=nb.share_above)])], ignore_index=True)
partB = E.groupby(["metric","level","scenario"]).agg(runs=("pct","size"), pct_min=("pct","min"), pct_max=("pct","max"), z_min=("z","min"), z_max=("z","max"),
                                                    rest_min=("rest_pct_like","min"), rest_max=("rest_pct_like","max"), share_min=("share","min"), share_max=("share","max")).reset_index()
with pd.ExcelWriter(MS / "source_data_figures.xlsx") as xw:
    f1a.to_excel(xw, sheet_name="Fig1a", index=False)
    f1b.to_excel(xw, sheet_name="Fig1b", index=False)
    F.reset_index().to_excel(xw, sheet_name="Fig2a", index=False)
    BA.reset_index().to_excel(xw, sheet_name="Fig2b", index=False)
    partA.to_excel(xw, sheet_name="EDTable1_A", index=False)
    partB.to_excel(xw, sheet_name="EDTable1_B", index=False)
    Nm.to_excel(xw, sheet_name="EDTable1_C", index=False)
    AV.to_excel(xw, sheet_name="EDTable1_D", index=False)
S = E[E.metric == "SRMER"]; Lr = E[E.metric == "LRMER"]; A = E[E.metric == "AER"]
l7 = Lr[Lr.scenario != "LowRECost_HighNGPrice"]; lx = Lr[Lr.scenario == "LowRECost_HighNGPrice"]
trace = [
 ("published gap %", "table_frameworks.csv", "framework==eGRID published; pct", R.iloc[0].pct),
 ("PNW share of HDC load %", "moesm6 state_summary", "OR+WA electricity_twh / total", 16.70),
 ("PNW eGRID rate g/kWh", "table_frameworks.csv", "pnw", R.iloc[0].pnw),
 ("PNW vs national %", "table_frameworks.csv", "pnw_pct", R.iloc[0].pnw_pct),
 ("rest-of-US eGRID g/kWh", "v2_consts.json", "egrid_rest", K["egrid_rest"]),
 ("US ex-OR/WA eGRID g/kWh", "v2_consts.json", "egrid_us_exPNW_plants", K["egrid_us_exPNW_plants"]),
 ("US ex-PNW BAs eGRID g/kWh", "v2_consts.json", "egrid_us_exPNW_BAs", K["egrid_us_exPNW_BAs"]),
 ("rest-of-US eGRID %", "v2_consts.json", "egrid_rest/egrid_us_exPNW_plants-1", rest_eg),
 ("rest-of-US OGE %", "v2_consts.json", "oge_rest/egrid_us_exPNW_plants-1", rest_oge),
 ("OGE national % (PUDs 0 / BPAT)", "table_frameworks.csv", "rows 1-2 pct", f"{R.iloc[1].pct:.2f} / {R.iloc[2].pct:.2f}"),
 ("Loudoun node p99 AER vs national %", "fig2a_nodes.csv", "VA AERp", F.loc["VA", "AERp"]),
 ("node AER all-load range under VA/OH remaps %", "node_mapping_sensitivity.csv", "aer_pct min/max VA,OH rows", f"{Nm.aer_pct.min():.1f} / {Nm.aer_pct.max():.1f}"),
 ("node AER rest-of-US range %", "node_mapping_sensitivity.csv", "aer_rest min/max", f"{Nm.aer_rest.min():.1f} / {Nm.aer_rest.max():.1f}"),
 ("Grant-Douglas node p4 AER / SRMER", "fig2a_nodes.csv", "WA AER, SRMER", f"{F.loc['WA','AER']:.1f} / {F.loc['WA','SRMER']:.1f}"),
 ("SRMER runs", "envelope_all.csv", "metric==SRMER", len(S)),
 ("SRMER all-load range %", "envelope_all.csv", "pct", f"{S.pct.min():.2f} / {S.pct.max():.2f}"),
 ("SRMER max under VA/OH/OR/WA remaps %", "node_mapping_sensitivity.csv", "srmer_pct max", Nm.srmer_pct.max()),
 ("SRMER rest-of-US range %", "envelope_all.csv", "rest_pct_like", f"{S.rest_pct_like.min():.1f} / {S.rest_pct_like.max():.1f}"),
 ("CV SRMER / LRMER / AER %", "envelope_all.csv", "cv", f"{S.cv.min():.1f}-{S.cv.max():.1f} / {Lr.cv.min():.1f}-{Lr.cv.max():.1f} / {A.cv.min():.1f}-{A.cv.max():.1f}"),
 ("SRMER rest-of-US range incl. VA/OH/OR/WA remaps %", "envelope_all.csv + node_mapping_sensitivity.csv", "rest_pct_like, srmer_rest", f"{min(S.rest_pct_like.min(), Nm.srmer_rest.min()):.1f} / {max(S.rest_pct_like.max(), Nm.srmer_rest.max()):.1f}"),
 ("central 2025 SRMER z, region / node (MidCase, CO2, base mapping)", "envelope_all.csv", "MidCase, base, CO2, SRMER, GEA / ReEDS", f"{b[(b.metric=='SRMER')&(b.gas=='CO2')&(b.level=='GEA')].z.iloc[0]:.3f} / {b[(b.metric=='SRMER')&(b.gas=='CO2')&(b.level=='ReEDS')].z.iloc[0]:.3f}"),
 ("eGRID share above 1.1x national %", "ed_table1_ba.csv", "TWh where eGRID_TO > 1.1 x 348.0", s10[0]),
 ("eGRID z", "v2_consts.json", "egrid_z", K["egrid_z"]),
 ("SRMER z range", "envelope_all.csv", "z", f"{S.z.min():.2f} / {S.z.max():.2f}"),
 ("LRMER z range", "envelope_all.csv", "z", f"{Lr.z.min():.2f} / {Lr.z.max():.2f}"),
 ("LRMER runs", "envelope_all.csv", "metric==LRMER", len(Lr)),
 ("LRMER 7-scenario range %", "envelope_all.csv", "pct", f"{l7.pct.min():.2f} / {l7.pct.max():.2f}"),
 ("LowRECost_HighNGPrice range %", "envelope_all.csv", "pct", f"{lx.pct.min():.2f} / {lx.pct.max():.2f}"),
 ("LowRECost_HighNGPrice runs below -5%", "envelope_all.csv", "pct<-5", f"{(lx.pct < -5).sum()} of {len(lx)}"),
 ("share above national, eGRID/OGE %", "table_frameworks.csv", "share_above", R.iloc[0].share_above),
 ("share marginal range %", "envelope_all.csv", "share, metric!=AER", f"{E[E.metric != 'AER'].share.min():.1f} / {E[E.metric != 'AER'].share.max():.1f}"),
 ("share Cambium AER range %", "envelope_all.csv", "share, AER", f"{A.share.min():.1f} / {A.share.max():.1f}"),
]
# ---- additional trace rows: every number in the main text and Methods ----
st = pd.read_csv(RAW / "moesm6" / "state_summary_central_total_output.csv").set_index("STUSPS")
pnw_share = st.loc[["OR", "WA"], "electricity_twh"].sum() / st.electricity_twh.sum()
us0 = R.iloc[0].us
c_pnw = 100 * pnw_share * (R.iloc[0].pnw / us0 - 1); c_rest = 100 * (1 - pnw_share) * (K["egrid_rest"] / us0 - 1)
oge = BA[BA.OGE_consumed.notna()]; untr = BA[BA.OGE_consumed.isna() & ~BA.index.isin(["GCPD", "DOPD", "PSEI", "PGE"])]
mid = E[(E.scenario == "MidCase") & (E.mapping == "base") & (E.metric == "AER") & (E.gas == "CO2") & (E.level == "GEA")].iloc[0]
lmin = lx.loc[lx.pct.idxmin()]
H = pd.read_csv(RES / "lrmer_horizon_weight_check.csv")
trace += [
 ("HDCs and BAs in the central inventory", "moesm6 ba_summary", "sum n_facilities; rows", f"{int(BA.HDCs.sum())} / {len(BA)}"),
 ("Grant + Douglas PUD facilities / TWh", "ed_table1_ba.csv", "GCPD+DOPD HDCs, TWh", f"{int(BA.loc[['GCPD','DOPD'],'HDCs'].sum())} / {TWH[['GCPD','DOPD']].sum():.2f}"),
 ("load-weighted contribution to published gap, PNW / rest (pp)", "table_frameworks.csv + v2_consts.json", "share x (rate/348 - 1)", f"{c_pnw:.2f} / {c_rest:.2f}"),
 ("PACW eGRID -> OGE g/kWh", "ed_table1_ba.csv", "PACW eGRID_TO, OGE_consumed", f"{BA.loc['PACW','eGRID_TO']:.1f} -> {BA.loc['PACW','OGE_consumed']:.1f}"),
 ("BPAT eGRID -> OGE g/kWh", "ed_table1_ba.csv", "BPAT eGRID_TO, OGE_consumed", f"{BA.loc['BPAT','eGRID_TO']:.1f} -> {BA.loc['BPAT','OGE_consumed']:.1f}"),
 ("HDC load share with OGE consumed rates %", "ed_table1_ba.csv + moesm6 ba_summary", "MOESM6 TWh where OGE_consumed present", 100 * TWH[oge.index].sum() / T),
 ("non-PNW BAs without OGE data: count / TWh / share of non-PNW load %", "ed_table1_ba.csv", "OGE_consumed missing, excl. GCPD DOPD PSEI PGE", f"{len(untr)} / {TWH[untr.index].sum():.2f} / {100 * TWH[untr.index].sum() / (T * (1 - pnw_share)):.1f}"),
 ("VA / OH node AER g/kWh", "fig2a_nodes.csv", "VA, OH AER", f"{F.loc['VA','AER']:.1f} / {F.loc['OH','AER']:.1f}"),
 ("OR / WA node AER vs national % (range)", "fig2a_nodes.csv", "OR, WA AERp", f"{F.loc['OR','AERp']:.1f} / {F.loc['WA','AERp']:.1f}"),
 ("OR / WA node SRMER vs national %", "fig2a_nodes.csv", "OR, WA SRp", f"{F.loc['OR','SRp']:.1f} / {F.loc['WA','SRp']:.1f}"),
 ("VA node SRMER vs national %", "fig2a_nodes.csv", "VA SRp", F.loc["VA", "SRp"]),
 ("Cambium national 2025 AER g/kWh", "envelope_all.csv", "MidCase AER CO2 us", mid.us),
 ("LowRECost_HighNGPrice minimum: years / r / level / gas", "envelope_all.csv", "argmin pct", f"{int(lmin.years)} / {lmin.r} / {lmin.level} / {lmin.gas}"),
 ("horizon-weighted load: max |change| all-load % / z / rest-of-US LRMER pp", "lrmer_horizon_weight_check.csv", "horizon minus start-year weights",
  f"{(H.pct_horizon - H.pct_start).abs().max():.1e} / {(H.z_horizon - H.z_start).abs().max():.4f} / {(H.rest_horizon - H.rest_start).abs().max():.2f}"),
 ("AVERT Uniform EE HDC vs national % (range over region assignments)", "avert_check.csv", "category Uniform EE", f"{AV[AV.category=='Uniform EE'].pct.min():.2f} / {AV[AV.category=='Uniform EE'].pct.max():.2f}"),
 ("AVERT Uniform EE z (range)", "avert_check.csv", "category Uniform EE", f"{AV[AV.category=='Uniform EE'].z.min():.3f} / {AV[AV.category=='Uniform EE'].z.max():.3f}"),
 ("AVERT Uniform EE PNW vs national %", "avert_check.csv", "category Uniform EE, base", av.pnw_pct),
 ("AVERT all profiles HDC vs national % (range)", "avert_check.csv", "all categories and mappings", f"{AV.pct.min():.2f} / {AV.pct.max():.2f}"),
 ("AVERT national recomputed vs published lb/MWh", "avert_check.csv", "Uniform EE", f"{av.national_recomputed:.2f} / {av.national_published:.2f}"),
 ("inventory: 67.7-98.7 TWh, 21.2-31.0 Mt, 54% fossil share", "Guidi et al. (2026), quoted", "not recomputed", "as published"),
]
pd.DataFrame(trace, columns=["quantity", "source_file", "field_or_filter", "value"]).to_csv(RES / "manuscript_numbers_trace.csv", index=False)
print("tables written")
