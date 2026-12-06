"""Matters Arising analysis: holds Guidi et al. (2026) central BA loads fixed and re-evaluates
intensity under eGRID total-output, OGE consumption-based, Cambium 2024 AER/SRMER/LRMER and eGRID NB."""
import pandas as pd, numpy as np, glob, csv, json
from config import RAW, INT, RES, FIG, MS, STYLE
L=0.45359237; D=str(RAW); OUT=str(RES)
ba=pd.read_csv(f'{D}/moesm6/ba_summary_central_total_output.csv').set_index('region_B_1')
st=pd.read_csv(f'{D}/moesm6/state_summary_central_total_output.csv').set_index('STUSPS')
W=ba.electricity_twh; T=W.sum(); ws=st.electricity_twh
U={'low':0.48,'central':0.58,'cont':0.663,'high':0.70}
eg=pd.read_pickle(INT/'ba.pkl').set_index('BACODE'); us=pd.read_pickle(INT/'us.pkl')
gea=pd.read_pickle(INT/'cam.pkl'); nat=pd.read_pickle(INT/'camnat.pkl'); rb=pd.read_pickle(INT/'camba.pkl')
USTO=us.USCO2RTA.iloc[0]*L; USNB=us.USNBCO2.iloc[0]*L
to=ba.ci_g_per_kwh; nb=(eg.BANBCO2*L)[W.index]
# OGE consumed (adjusted = biomass-adjusted, eGRID-comparable)
oge=to.copy()
for f in glob.glob(f'{D}/oge/*.csv'):
    k=f.split('_')[-1][:-4].upper(); oge[k]=pd.read_csv(f).iloc[0].consumed_co2_rate_lb_per_mwh_for_electricity_adjusted*L
oge_cov=[k for k in oge.index if not np.isclose(oge[k],to[k]) or k in ('ERCO',)]
oge_b=oge.copy(); oge_b[['GCPD','DOPD']]=oge['BPAT']
GEA={'VA':'PJM_East','OH':'PJM_East','PA':'PJM_East','IL':'PJM_West','IA':'MISO_North','NE':'SPP_North','OK':'SPP_South','TX':'ERCOT','AL':'SERTP','TN':'SERTP','GA':'SERTP','SC':'SERTP','NC':'SERTP','NV':'NorthernGrid_South','UT':'NorthernGrid_South','WY':'WestConnect_North','NM':'WestConnect_South','CA':'CAISO','CO':'WestConnect_North','NY':'NYISO','AZ':'WestConnect_South','OR':'NorthernGrid_West','WA':'NorthernGrid_West'}
PNWs=['OR','WA']; PNWb=['PACW','BPAT','GCPD','DOPD','PSEI','PGE']
def lev(df,metric,key,start,n,r):
    out={}
    for g,gd in df.groupby(key):
        s=gd.set_index('t')[metric].sort_index(); y=np.arange(start,start+n); v=np.interp(y,s.index,s.values); w=1/(1+r)**(y-start); out[g]=(v*w).sum()/w.sum()
    return pd.Series(out)
def natlev(metric,sc,start,n,r):
    s=nat[nat.scenario==sc].set_index('t')[metric].sort_index(); y=np.arange(start,start+n); v=np.interp(y,s.index,s.values); w=1/(1+r)**(y-start); return (v*w).sum()/w.sum()
rows=[]
def rec(name,family,vals,usv,weights,unit='CO2'):
    m=np.average(vals,weights=weights); sh=weights[vals>usv].sum()/weights.sum()
    if weights.index.equals(ws.index): p=np.average(vals[PNWs],weights=ws[PNWs]); r_=np.average(vals.drop(PNWs),weights=ws.drop(PNWs))
    else: p=np.average(vals[PNWb],weights=W[PNWb]); r_=np.average(vals.drop(PNWb),weights=W.drop(PNWb))
    d=dict(framework=name,family=family,gas=unit,hdc=m,us=usv,pct=100*(m/usv-1),share_above=100*sh,pnw=p,rest=r_,pnw_pct=100*(p/usv-1),rest_pct=100*(r_/usv-1))
    for k,u in U.items(): d[f'Mt_{k}']=m*T*u/0.58/1000
    rows.append(d)
rec('eGRID BA total-output (published)','attributional',to,USTO,W)
rec('OGE consumption-based, PUDs at eGRID 0','attributional',oge,USTO,W)
rec('OGE consumption-based, PUDs at BPAT consumed','attributional',oge_b,USTO,W)
for sc,met,lab,gas in [('MidCase','aer_load_co2_c','Cambium 2025 AER','CO2'),('MidCase','srmer_co2_c','Cambium 2025 SRMER','CO2'),('MidCase','srmer_co2e','Cambium 2025 SRMER','CO2e'),('HighDemandGrowth','srmer_co2_c','Cambium 2025 SRMER HighDemandGrowth','CO2')]:
    g=gea[(gea.scenario==sc)&(gea.t==2025)].set_index('gea')[met]; v=pd.Series({s:g[GEA[s]] for s in ws.index}); usv=nat[(nat.scenario==sc)&(nat.t==2025)].iloc[0][met]
    rec(lab,'attributional' if 'AER' in lab else 'short-run marginal',v,usv,ws,gas)
g=lev(gea[gea.scenario=='MidCase'],'lrmer_co2_c','gea',2025,20,0); rec('Cambium 20-yr LRMER (GEA, r=0)','long-run marginal',pd.Series({s:g[GEA[s]] for s in ws.index}),natlev('lrmer_co2_c','MidCase',2025,20,0),ws)
g=lev(gea[gea.scenario=='MidCase'],'lrmer_co2e','gea',2025,20,0); rec('Cambium 20-yr LRMER (GEA, r=0)','long-run marginal',pd.Series({s:g[GEA[s]] for s in ws.index}),natlev('lrmer_co2e','MidCase',2025,20,0),ws,'CO2e')
RB={'VA':'p99','OH':'p112','PA':'z122','IL':'p80','IA':'p70','NE':'p41','OK':'p51','TX':'p63','AL':'p89','TN':'p92','GA':'p94','SC':'p96','NC':'p97','NV':'p13','UT':'p25','WY':'p24','NM':'p31','CA':'p9','CO':'p33','NY':'p127','AZ':'p28','OR':'p5','WA':'p4'}
g=lev(rb[rb.scenario=='MidCase'],'lrmer_co2_c','r',2025,20,0); rec('Cambium 20-yr LRMER (ReEDS BA, r=0)','long-run marginal',pd.Series({s:g[RB[s]] for s in ws.index}),natlev('lrmer_co2_c','MidCase',2025,20,0),ws)
rec('eGRID BA non-baseload (ED only)','screening proxy',nb,USNB,W)
R=pd.DataFrame(rows); R.to_csv(f'{OUT}/table_frameworks.csv',index=False)
# 48-run grids
grid=[]
for lvl,df,key,mp in [('GEA',gea,'gea',GEA),('ReEDS BA',rb,'r',RB)]:
  for sc in ['MidCase','HighDemandGrowth']:
    for met in ['lrmer_co2_c','lrmer_co2e']:
      for n in [15,20]:
        for start in [2025,2026]:
          for r in [0,0.03,0.07]:
            g=lev(df[df.scenario==sc],met,key,start,n,r); v=pd.Series({s:g[mp[s]] for s in ws.index}); usv=natlev(met,sc,start,n,r); m=np.average(v,weights=ws)
            grid.append(dict(level=lvl,scenario=sc,gas='CO2' if met.endswith('_c') else 'CO2e',years=n,start=start,r=r,hdc=m,us=usv,pct=100*(m/usv-1),share=100*ws[v>usv].sum()/ws.sum(),Mt_central=m*T/1000))
G=pd.DataFrame(grid); G.to_csv(f'{OUT}/lrmer_grid_96runs.csv',index=False)
print(R[['framework','gas','hdc','us','pct','share_above','pnw_pct','rest_pct','Mt_low','Mt_central','Mt_high']].round(1).to_string())
print(G.groupby('level')[['pct','share','Mt_central']].agg(['min','max']).round(2))
# per-BA ED table
gea25=gea[(gea.scenario=='MidCase')&(gea.t==2025)].set_index('gea')
BAST={'PJM':'VA','MISO':'IA','SWPP':'NE','PACW':'OR','BPAT':'OR','ERCO':'TX','TVA':'TN','SRP':'AZ','DUK':'NC','GCPD':'WA','SOCO':'GA','NEVP':'NV','SCEG':'SC','PACE':'UT','WACM':'WY','AZPS':'AZ','PNM':'NM','DOPD':'WA','CISO':'CA','NYIS':'NY','PSEI':'WA','PSCO':'CO','PGE':'OR'}
lr=lev(gea[gea.scenario=='MidCase'],'lrmer_co2_c','gea',2025,20,0)
E=pd.DataFrame({'HDCs':ba.n_facilities,'TWh':W.round(3),'eGRID_TO':to.round(1),'OGE_consumed':[round(oge[b],1) if b in ('PJM','MISO','SWPP','PACW','BPAT','ERCO','TVA','NEVP','PACE','CISO') else np.nan for b in W.index],'eGRID_NB':nb.round(1),'gen_TWh':(eg.BANGENAN/1e6)[W.index].round(2)})
E['GEA']=['PJM_East/PJM_West' if b=='PJM' else ('SPP_North/SPP_South' if b=='SWPP' else GEA[BAST[b]]) for b in W.index]
E.to_csv(f'{OUT}/ed_table1_ba.csv')
json.dump({'T':T,'USTO':USTO,'USNB':USNB},open(f'{OUT}/consts.json','w'))

