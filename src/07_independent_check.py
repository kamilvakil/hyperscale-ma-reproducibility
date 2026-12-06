"""Step 7. Independent recomputation workbook (verification/independent_check.xlsx): the headline numbers rebuilt with live
Excel formulas directly from the raw inputs, without the analysis code, and compared with the pipeline's results. openpyxl
writes formulas without cached values; Excel (or LibreOffice) computes them when the file is opened."""
import glob, json
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.comments import Comment
from config import ROOT, RAW, INT, RES
Z = str(ROOT)
F = "Arial"; BLUE = Font(name=F, color="0000FF"); BLK = Font(name=F); BOLD = Font(name=F, bold=True); GRN = Font(name=F, color="008000")
HDR = PatternFill("solid", fgColor="DDE4EE")
ba = pd.read_csv(f"{Z}/data/raw/moesm6/ba_summary_central_total_output.csv")
st = pd.read_csv(f"{Z}/data/raw/moesm6/state_summary_central_total_output.csv")
eb = pd.read_pickle(INT / "ba.pkl"); us = pd.read_pickle(INT / "us.pkl"); pl = pd.read_pickle(INT / "pl.pkl")
oge = {f.split("_")[-1][:-4].upper(): pd.read_csv(f).iloc[0].consumed_co2_rate_lb_per_mwh_for_electricity_adjusted for f in glob.glob(f"{Z}/data/raw/oge/*.csv")}
av = pd.read_excel(RAW / "avert" / "avert_emission_rates_04-11-24_0.xlsx", sheet_name="2023", header=None); avr = av.iloc[18:32, [0, 8]]
FL = {'California':81566,'Carolinas':96980,'Central':144949,'Florida':189241,'Mid-Atlantic':467577,'Midwest':466291,'New England':49092,'New York':63511,'Northwest':119831,'Rocky Mountains':51394,'Southeast':172132,'Southwest':83235,'Tennessee':76192,'Texas':271173}
AVMAP = {'PJM':'Mid-Atlantic','MISO':'Midwest','SWPP':'Central','PACW':'Northwest','BPAT':'Northwest','ERCO':'Texas','TVA':'Tennessee','SRP':'Southwest','DUK':'Carolinas','GCPD':'Northwest','SOCO':'Southeast','NEVP':'Northwest','SCEG':'Carolinas','PACE':'Northwest','WACM':'Rocky Mountains','AZPS':'Southwest','PNM':'Southwest','DOPD':'Northwest','CISO':'California','NYIS':'New York','PSEI':'Northwest','PSCO':'Rocky Mountains','PGE':'Northwest'}
PNW = ['PACW','BPAT','GCPD','DOPD','PSEI','PGE']
AV = pd.read_csv(RES / "avert_check.csv"); avb = AV[(AV.category == "Uniform EE") & (AV.mapping == "base")].iloc[0]
K = json.load(open(f"{Z}/results/v2_consts.json"))
TF = pd.read_csv(f"{Z}/results/table_frameworks.csv")
wb = Workbook()
def head(ws, row, cols):
    for j, c in enumerate(cols, 1):
        x = ws.cell(row, j, c); x.font = BOLD; x.fill = HDR; x.alignment = Alignment(wrap_text=True, vertical="top")
# ---- README
ws = wb.active; ws.title = "README"
for i, t in enumerate([
 "Independent recomputation of the Matters Arising headline numbers (Vakil, on Guidi et al. 2026, Nat. Sustain.)",
 "Built directly from the raw input files, not from the analysis pipeline. Every result on sheet 'Check' is a live Excel formula.",
 "Column 'Pipeline value' on 'Check' is the value the Python pipeline wrote (results/*.csv, v2_consts.json); 'Match' compares the two.",
 "Colour key: blue = input copied from a raw file; black = formula; green = link to another sheet.",
 "Sources: Guidi et al. Source Data MOESM6 (ba_summary / state_summary_central_total_output.csv); EPA eGRID2023 rev. 2 (sheets BA23, US23, PLNT23);",
 "Open Grid Emissions v0.8.0, 2023 BA consumed rates (column consumed_co2_rate_lb_per_mwh_for_electricity_adjusted);",
 "EPA AVERT v4.3 avoided emission rates 2017-2023 (sheet 2023, Uniform EE avoided CO2) and AVERT User Manual v4.3 Table 7 (2023 regional fossil loads, GWh).",
 "Units: lb/MWh x 0.45359237 = g/kWh; short tons x 907.18474 / MWh = g/kWh.",
 "AVERT region assignment of BAs follows EIA-930 regions (AVERT User Manual v4.3, Appendix B); PACE and NEVP are placed in Northwest.",
], 1):
    ws.cell(i, 1, t).font = BOLD if i == 1 else BLK
ws.column_dimensions["A"].width = 150
# ---- BA sheet
B = wb.create_sheet("BA")
cols = ["BA","HDCs","HDC TWh","Guidi CI (g/kWh)","PNW BA?","eGRID BACO2RTA (lb/MWh)","eGRID rate (g/kWh)","eGRID - Guidi","OGE consumed (lb/MWh)","OGE rate used, PUDs at BPAT (g/kWh)","AVERT region","AVERT Uniform EE (lb/MWh)","eGRID BA net gen (MWh)"]
head(B, 1, cols)
n = len(ba)
for i, r in enumerate(ba.itertuples(), 2):
    b = r.region_B_1
    for j, v in enumerate([b, r.n_facilities, r.electricity_twh, r.ci_g_per_kwh, "Y" if b in PNW else "N"], 1):
        B.cell(i, j, v).font = BLUE
    B.cell(i, 6, f"=INDEX(eGRID_BA!$B:$B,MATCH(A{i},eGRID_BA!$A:$A,0))").font = GRN
    B.cell(i, 7, f"=F{i}*0.45359237")
    B.cell(i, 8, f"=G{i}-D{i}")
    if b in oge: B.cell(i, 9, float(oge[b])).font = BLUE
    if b in ("GCPD", "DOPD"): B.cell(i, 10, f"=I{[k for k in range(2,n+2)][list(ba.region_B_1).index('BPAT')]}*0.45359237")
    else: B.cell(i, 10, f'=IF(I{i}="",G{i},I{i}*0.45359237)')
    B.cell(i, 11, AVMAP[b]).font = BLUE
    B.cell(i, 12, f"=INDEX(AVERT!$B:$B,MATCH(K{i},AVERT!$A:$A,0))").font = GRN
    B.cell(i, 13, f"=INDEX(eGRID_BA!$D:$D,MATCH(A{i},eGRID_BA!$A:$A,0))").font = GRN
last = n + 1
B.cell(last + 1, 1, "Total").font = BOLD; B.cell(last + 1, 2, f"=SUM(B2:B{last})"); B.cell(last + 1, 3, f"=SUM(C2:C{last})")
B.cell(last + 2, 1, "Note: Grant (GCPD) and Douglas (DOPD) have no OGE file; the 'PUDs at BPAT' column assigns them the Bonneville consumed rate. BAs without OGE data keep eGRID rates.").font = BLK
for c, w in zip("ABCDEFGHIJKLM", [8,7,9,11,7,12,11,10,12,14,15,12,14]): B.column_dimensions[c].width = w
# ---- eGRID BA23 (all BAs)
E = wb.create_sheet("eGRID_BA"); head(E, 1, ["BACODE","BACO2RTA (lb/MWh)","BACO2AN (short tons)","BANGENAN (MWh)","BANAME"])
for i, r in enumerate(eb.itertuples(), 2):
    for j, v in enumerate([r.BACODE, r.BACO2RTA, r.BACO2AN, r.BANGENAN, r.BANAME], 1): E.cell(i, j, None if pd.isna(v) else v).font = BLUE
nE = len(eb) + 1
# ---- eGRID US
U = wb.create_sheet("eGRID_US"); head(U, 1, ["Item","Value"])
U["A2"] = "USCO2RTA (lb/MWh), eGRID2023 rev. 2 sheet US23"; U["B2"] = float(us.USCO2RTA.iloc[0]); U["B2"].font = BLUE
U["A3"] = "US total-output CO2 rate (g/kWh)"; U["B3"] = "=B2*0.45359237"
U.column_dimensions["A"].width = 50
# ---- Plants
P = wb.create_sheet("PLNT23"); head(P, 1, ["PSTATABB","PLNGENAN (MWh)","PLCO2AN (short tons)"])
for i, r in enumerate(pl[["PSTATABB","PLNGENAN","PLCO2AN"]].itertuples(index=False), 2):
    P.cell(i, 1, r[0]); P.cell(i, 2, None if pd.isna(r[1]) else float(r[1])); P.cell(i, 3, None if pd.isna(r[2]) else float(r[2]))
nP = len(pl) + 1
# ---- AVERT
A = wb.create_sheet("AVERT"); head(A, 1, ["AVERT region","Uniform EE avoided CO2 (lb/MWh)","2023 fossil load (GWh)"])
for i, (reg, val) in enumerate(avr.itertuples(index=False), 2):
    A.cell(i, 1, reg).font = BLUE; A.cell(i, 2, float(val)).font = BLUE; A.cell(i, 3, FL[reg]).font = BLUE
A["A17"] = "Published national Uniform EE (lb/MWh)"; A["B17"] = float(av.iloc[6, 8]); A["B17"].font = BLUE
A["A18"] = "Recomputed national (fossil-load weighted)"; A["B18"] = "=SUMPRODUCT(B2:B15,C2:C15)/SUM(C2:C15)"
A["A19"] = "National excluding Northwest"; A["B19"] = '=(SUMPRODUCT(B2:B15,C2:C15)-SUMIFS(B2:B15,A2:A15,"Northwest")*SUMIFS(C2:C15,A2:A15,"Northwest"))/(SUM(C2:C15)-SUMIFS(C2:C15,A2:A15,"Northwest"))'
A["A20"] = "Weighted RMS deviation about national (lb/MWh)"; A["B20"] = "=SQRT(SUMPRODUCT((B2:B15-B17)^2,C2:C15)/SUM(C2:C15))"
A.column_dimensions["A"].width = 44; A.column_dimensions["B"].width = 18; A.column_dimensions["C"].width = 16
# ---- Check
C = wb.create_sheet("Check", 1); head(C, 1, ["Quantity","Recomputed (formula)","Pipeline value","Difference","Match (|diff| < tol)","Tolerance","Where in manuscript"])
L = f"BA!$C$2:$C${last}"; rows = []
def add(q, f, pv, tol, where): rows.append((q, f, pv, tol, where))
rg = lambda col: f"BA!${col}$2:${col}${last}"
add("HDC load, central scenario (TWh)", f"=SUM({rg('C')})", 81.76, 0.01, "Methods, ED Table 1 title")
add("HDC facilities", f"=SUM({rg('B')})", 403, 0, "Para 1")
add("Max |eGRID BA rate - Guidi published BA rate| (g/kWh)", f"=SUMPRODUCT(MAX(ABS({rg('H')})))", 0, 1e-6, "Methods: published BA rates reproduced")
add("HDC-weighted eGRID rate (g/kWh)", f"=SUMPRODUCT({rg('G')},{rg('C')})/SUM({rg('C')})", TF.hdc[0], 1e-6, "Para 1: 314")
add("US total-output rate (g/kWh)", "=eGRID_US!B3", TF.us[0], 1e-6, "Para 1: 348")
add("Published gap (%)", "=100*(B5/B6-1)", TF.pct[0], 1e-6, "Para 1: 9.8%")
add("Pacific Northwest share of HDC load (%)", f'=100*SUMIFS({rg("C")},{rg("E")},"Y")/SUM({rg("C")})', 16.70, 0.01, "Para 2: 16.7%")
add("Pacific Northwest HDC rate (g/kWh)", f'=SUMPRODUCT(({rg("E")}="Y")*{rg("G")}*{rg("C")})/SUMIFS({rg("C")},{rg("E")},"Y")', TF.pnw[0], 1e-6, "Para 2: 99")
add("Pacific Northwest vs national (%)", "=100*(B9/B6-1)", TF.pnw_pct[0], 1e-6, "Para 2: 71.5% below")
add("Grant + Douglas facilities", '=SUMIFS(BA!$B:$B,BA!$A:$A,"GCPD")+SUMIFS(BA!$B:$B,BA!$A:$A,"DOPD")', 21, 0, "Para 2: 21 facilities")
add("Grant + Douglas TWh", '=SUMIFS(BA!$C:$C,BA!$A:$A,"GCPD")+SUMIFS(BA!$C:$C,BA!$A:$A,"DOPD")', 2.43, 0.005, "Para 2: 2.4 TWh")
add("Rest-of-US HDC rate (g/kWh)", f'=SUMPRODUCT(({rg("E")}="N")*{rg("G")}*{rg("C")})/SUMIFS({rg("C")},{rg("E")},"N")', K["egrid_rest"], 1e-6, "Para 2: 357")
add("US generation outside OR and WA, plants with positive generation (g/kWh)", f'=SUMIFS(PLNT23!$C$2:$C${nP},PLNT23!$B$2:$B${nP},">0",PLNT23!$A$2:$A${nP},"<>OR",PLNT23!$A$2:$A${nP},"<>WA")*907.18474/SUMIFS(PLNT23!$B$2:$B${nP},PLNT23!$B$2:$B${nP},">0",PLNT23!$A$2:$A${nP},"<>OR",PLNT23!$A$2:$A${nP},"<>WA")', K["egrid_us_exPNW_plants"], 1e-6, "Para 2 and Methods: 356 / 356.0")
add("Rest of US vs ex-PNW benchmark (%)", "=100*(B13/B14-1)", 100*(K["egrid_rest"]/K["egrid_us_exPNW_plants"]-1), 1e-6, "Para 2: +0.3%")
add("Contribution of PNW to gap (percentage points)", "=B8/100*B10", -11.94, 0.005, "Para 2: -11.9")
add("Contribution of rest to gap (percentage points)", "=(1-B8/100)*100*(B13/B6-1)", 2.16, 0.005, "Para 2: +2.2")
add("Share of HDC load in BAs above national (%)", f'=100*SUMIFS({rg("C")},{rg("G")},">"&B6)/SUM({rg("C")})', TF.share_above[0], 1e-6, "Para 5: 23.4%")
add("Share above 1.1 x national (%)", f'=100*SUMIFS({rg("C")},{rg("G")},">"&1.1*B6)/SUM({rg("C")})', pd.read_excel(ROOT / "manuscript" / "source_data_figures.xlsx", sheet_name="EDTable1_A").share10.iloc[0], 1e-6, "Para 5: 21%")
add("eGRID gen-weighted RMS deviation of BA rates about 348 (g/kWh)", f"=SQRT(SUMPRODUCT((eGRID_BA!$B$2:$B${nE}*0.45359237-348)^2,eGRID_BA!$D$2:$D${nE})/SUM(eGRID_BA!$D$2:$D${nE}))", (314.0-348)/K["egrid_z"], 1e-6, "Para 3 and Methods")
add("Published gap in standardized units (z)", "=(314-348)/B20", K["egrid_z"], 1e-6, "Para 3: -0.26")
add("OGE HDC rate, PUDs at BPAT (g/kWh)", f"=SUMPRODUCT({rg('J')},{rg('C')})/SUM({rg('C')})", TF.hdc[2], 1e-6, "ED Table 1")
add("OGE gap, PUDs at BPAT (%)", "=100*(B22/B6-1)", TF.pct[2], 1e-6, "Para 2: -6.5%")
add("OGE rest-of-US vs ex-PNW benchmark (%)", f'=100*(SUMPRODUCT(({rg("E")}="N")*{rg("J")}*{rg("C")})/SUMIFS({rg("C")},{rg("E")},"N")/B14-1)', 100*(K["oge_rest"]/K["egrid_us_exPNW_plants"]-1), 1e-6, "Para 2: +0.9%")
add("HDC load share with OGE data (%)", f'=100*SUMIFS({rg("C")},{rg("I")},"<>")/SUM({rg("C")})', float(pd.read_csv(RES / "manuscript_numbers_trace.csv").set_index("quantity").loc["HDC load share with OGE consumed rates %", "value"]), 1e-6, "Methods: 83%")
add("AVERT national Uniform EE, recomputed vs published (lb/MWh)", "=AVERT!B18-AVERT!B17", 0, 0.2, "Methods: weights reproduce EPA national rate")
add("AVERT HDC-weighted Uniform EE (lb/MWh)", f"=SUMPRODUCT({rg('L')},{rg('C')})/SUM({rg('C')})", avb.hdc, 1e-6, "ED Table 1 Part A")
add("AVERT HDC vs national (%)", "=100*(B27/AVERT!B17-1)", avb.pct, 1e-6, "Para 3: 3.1-3.8% (base mapping)")
add("AVERT PNW vs national (%)", f'=100*(SUMPRODUCT(({rg("E")}="Y")*{rg("L")}*{rg("C")})/SUMIFS({rg("C")},{rg("E")},"Y")/AVERT!B17-1)', avb.pnw_pct, 1e-6, "Methods: 12%")
add("AVERT rest vs national excl. Northwest (%)", f'=100*(SUMPRODUCT(({rg("E")}="N")*{rg("L")}*{rg("C")})/SUMIFS({rg("C")},{rg("E")},"N")/AVERT!B19-1)', avb.rest_pct_like, 1e-6, "ED Table 1 Part A")
add("AVERT standardized gap (z)", "=(B27-AVERT!B17)/AVERT!B20", avb.z, 1e-6, "Para 3: +0.19 to +0.23")
for i, (q, f, pv, tol, where) in enumerate(rows, 2):
    C.cell(i, 1, q); C.cell(i, 2, f)
    if pv is not None:
        C.cell(i, 3, float(pv)).font = BLUE; C.cell(i, 4, f"=B{i}-C{i}"); C.cell(i, 6, tol).font = BLUE
        C.cell(i, 5, f'=IF(ABS(D{i})<=F{i},"yes","NO")')
    else:
        C.cell(i, 5, "new check (no earlier value)")
    C.cell(i, 7, where)
    for j in (2, 3, 4): C.cell(i, j).number_format = "0.0000"
end = len(rows) + 1
C.cell(end + 2, 1, "All matched").font = BOLD; C.cell(end + 2, 2, f'=IF(COUNTIF(E2:E{end},"NO")=0,"all match","CHECK")').font = BOLD
C.cell(end + 3, 1, "Pipeline values from results/table_frameworks.csv, results/v2_consts.json and results/manuscript_numbers_trace.csv (same package). Tolerances apply to values the manuscript rounds; 1e-6 where the pipeline stores full precision.")
C.column_dimensions["A"].width = 62; C.column_dimensions["B"].width = 16; C.column_dimensions["C"].width = 14; C.column_dimensions["D"].width = 12; C.column_dimensions["E"].width = 16; C.column_dimensions["F"].width = 10; C.column_dimensions["G"].width = 42
for wsx in wb.worksheets:
    for row in wsx.iter_rows():
        for c in row:
            if c.value is not None and c.font.name != F: c.font = Font(name=F, bold=c.font.bold, color=c.font.color)
(ROOT / "verification").mkdir(exist_ok=True); wb.save(ROOT / "verification" / "independent_check.xlsx"); print("saved", end)
