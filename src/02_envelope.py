import pandas as pd,numpy as np,itertools,json
from config import RAW, INT, RES, FIG, MS, STYLE
D=str(RAW); O=str(RES); L=0.45359237
st=pd.read_csv(f'{D}/moesm6/state_summary_central_total_output.csv').set_index('STUSPS'); w=st.electricity_twh; T=w.sum()
ba=pd.read_csv(f'{D}/moesm6/ba_summary_central_total_output.csv').set_index('region_B_1'); W=ba.electricity_twh
g=pd.read_pickle(INT/'cam.pkl'); rb=pd.read_pickle(INT/'camba.pkl'); nat=pd.read_pickle(INT/'camnat.pkl'); pl=pd.read_pickle(INT/'pl.pkl'); egba=pd.read_pickle(INT/'ba.pkl').set_index('BACODE')
GEA={'VA':'PJM_East','OH':'PJM_East','PA':'PJM_East','IL':'PJM_West','IA':'MISO_North','NE':'SPP_North','OK':'SPP_South','TX':'ERCOT','AL':'SERTP','TN':'SERTP','GA':'SERTP','SC':'SERTP','NC':'SERTP','NV':'NorthernGrid_South','UT':'NorthernGrid_South','WY':'WestConnect_North','NM':'WestConnect_South','CA':'CAISO','CO':'WestConnect_North','NY':'NYISO','AZ':'WestConnect_South','OR':'NorthernGrid_West','WA':'NorthernGrid_West'}
RB={'VA':'p99','OH':'p112','PA':'z122','IL':'p80','IA':'p70','NE':'p41','OK':'p51','TX':'p63','AL':'p89','TN':'p92','GA':'p94','SC':'p96','NC':'p97','NV':'p13','UT':'p25','WY':'p24','NM':'p31','CA':'p9','CO':'p33','NY':'p127','AZ':'p28','OR':'p5','WA':'p4'}
ALT={'GEA':[{},{'WY':'NorthernGrid_East'}],'ReEDS':[{},{'TX':'p59'},{'TX':'p66'},{'IA':'p45'},{'NV':'p12'},{'NM':'p47'},{'IL':'p81'},{'WY':'p22'},{'SC':'p95'},{'UT':'p26'},{'NE':'p40'},{'OK':'p50'},{'CA':'p10'},{'AL':'p90'},{'NC':'p98'}]}
PNW=['OR','WA']
def regional(df,key,met,sc,start=None,n=None,r=None):
    d=df[df.scenario==sc]
    if start is None: return d[d.t==2025].set_index(key)[met], d[d.t==2025].set_index(key).enduse_load
    out={};ld={}
    for k,gd in d.groupby(key):
        s=gd.set_index('t').sort_index(); y=np.arange(start,start+n); wt=1/(1+r)**(y-start)
        out[k]=(np.interp(y,s.index,s[met].values)*wt).sum()/wt.sum(); ld[k]=np.interp(start,s.index,s.enduse_load.values)
    return pd.Series(out),pd.Series(ld)
def natval(met,sc,start=None,n=None,r=None):
    s=nat[nat.scenario==sc].set_index('t')[met].sort_index()
    if start is None: return s[2025]
    y=np.arange(start,start+n); wt=1/(1+r)**(y-start); return (np.interp(y,s.index,s.values)*wt).sum()/wt.sum()
def stats(rates,load,mp,usv,exkeys):
    v=pd.Series({s:rates[mp[s]] for s in w.index}); m=np.average(v,weights=w)
    # ex-PNW benchmark: national load-weighted excluding PNW regions
    keep=[k for k in rates.index if k not in exkeys]; usx=np.average(rates[keep],weights=load[keep])
    rest=np.average(v.drop(PNW),weights=w.drop(PNW)); pnw=np.average(v[PNW],weights=w[PNW])
    # dispersion: load-weighted SD of regional rates / national; HDC z
    sd=np.sqrt(np.average((rates-usv)**2,weights=load)); cv=sd/usv
    return dict(hdc=m,us=usv,pct=100*(m/usv-1),share=100*w[v>usv].sum()/T,share10=100*w[v>1.1*usv].sum()/T,pnw_pct=100*(pnw/usv-1),rest=rest,us_exPNW=usx,rest_pct_like=100*(rest/usx-1),cv=100*cv,z=(m-usv)/sd)
rows=[]
for lvl,df,key,base in [('GEA',g,'gea',GEA),('ReEDS',rb,'r',RB)]:
    ex=['NorthernGrid_West'] if lvl=='GEA' else sorted(rb[rb.state.isin(PNW)].r.unique())
    for sc in g.scenario.unique():
        for alt in ALT[lvl]:
            mp=dict(base,**alt); tag=';'.join(f'{k}={v}' for k,v in alt.items()) or 'base'
            for met in ['aer_load_co2_c','srmer_co2_c','srmer_co2e']:
                rt,ld=regional(df,key,met,sc); rows.append(dict(level=lvl,scenario=sc,mapping=tag,metric=met.split('_')[0].upper(),gas='CO2e' if met.endswith('co2e') else 'CO2',years=1,start=2025,r=np.nan,**stats(rt,ld,mp,natval(met,sc),ex)))
            for met,n,start,r in itertools.product(['lrmer_co2_c','lrmer_co2e'],[15,20],[2025,2026],[0,0.03,0.07]):
                rt,ld=regional(df,key,met,sc,start,n,r); rows.append(dict(level=lvl,scenario=sc,mapping=tag,metric='LRMER',gas='CO2e' if met.endswith('co2e') else 'CO2',years=n,start=start,r=r,**stats(rt,ld,mp,natval(met,sc,start,n,r),ex)))
E=pd.DataFrame(rows); E.to_csv(f'{O}/envelope_all.csv',index=False)
print(len(E))
print(E.groupby(['metric','level'])[['pct','share','share10','pnw_pct','rest_pct_like','cv','z']].agg(['min','max']).round(1).to_string())
b=E[(E.scenario=='MidCase')&(E.mapping=='base')&(((E.metric!='LRMER'))|((E.years==20)&(E.start==2025)&(E.r==0)))]
print(b[['level','metric','gas','hdc','us','pct','share','share10','pnw_pct','rest','us_exPNW','rest_pct_like','cv','z']].round(2).to_string())
# eGRID / OGE like-for-like
p=pl[pl.PLNGENAN>0]; x=p[~p.PSTATABB.isin(PNW)]; usx=x.PLCO2AN.sum()*907.18474/x.PLNGENAN.sum()
pnwba=['PACW','BPAT','GCPD','DOPD','PSEI','PGE']; to=ba.ci_g_per_kwh; rest=np.average(to.drop(pnwba),weights=W.drop(pnwba))
bb=egba.drop(pnwba,errors='ignore'); usx2=bb.BACO2AN.sum()*907.18474/bb.BANGENAN.sum()
# eGRID dispersion across BAs (gen-weighted)
r_=egba.BACO2RTA*L; gw=egba.BANGENAN; sd=np.sqrt(np.average((r_-348)**2,weights=gw))
print('eGRID ex OR/WA plants',usx,'ex PNW BAs',usx2,'rest',rest, 'rest like (plants)',100*(rest/usx-1),'(BAs)',100*(rest/usx2-1),'eGRID BA cv',100*sd/348,'z',(314.0-348)/sd)
import glob
oge=to.copy()
for f in glob.glob(f'{D}/oge/*.csv'):
    k=f.split('_')[-1][:-4].upper(); oge[k]=pd.read_csv(f).iloc[0].consumed_co2_rate_lb_per_mwh_for_electricity_adjusted*L
oge[['GCPD','DOPD']]=oge['BPAT']; ro=np.average(oge.drop(pnwba),weights=W.drop(pnwba)); print('OGE rest',ro,100*(ro/usx-1))
json.dump(dict(egrid_us_exPNW_plants=usx,egrid_us_exPNW_BAs=usx2,egrid_rest=rest,egrid_cv=100*sd/348,egrid_z=(314.0-348)/sd,oge_rest=ro),open(f'{O}/v2_consts.json','w'),indent=1)
