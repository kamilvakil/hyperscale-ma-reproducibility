import pandas as pd,numpy as np,json,glob,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from config import RAW, INT, RES, FIG, MS, STYLE
plt.style.use(STYLE)
O=str(RES); OF=str(FIG); D=str(RAW); L=0.45359237
E=pd.read_csv(f'{O}/envelope_all.csv'); K=json.load(open(f'{O}/v2_consts.json')); R=pd.read_csv(f'{O}/table_frameworks.csv')
C=['#0072B2','#D55E00','#009E73','#CC79A7','#E69F00','#56B4E9','#000000']
base=lambda lvl,met,gas='CO2': E[(E.level==lvl)&(E.metric==met)&(E.gas==gas)&(E.scenario=='MidCase')&(E.mapping=='base')&((E.metric!='LRMER')|((E.years==20)&(E.start==2025)&(E.r==0)))].iloc[0]
rows=[('eGRID total-output\n(published, BA)',R.iloc[0].pct,R.iloc[0].pnw_pct,100*(K['egrid_rest']/K['egrid_us_exPNW_plants']-1),None,'A'),
('OGE consumption-\nbased 2023 (BA)',R.iloc[2].pct,R.iloc[2].pnw_pct,100*(K['oge_rest']/K['egrid_us_exPNW_plants']-1),pd.DataFrame({'pct':[R.iloc[1].pct,R.iloc[2].pct]}),'A')]
for lvl,lab in [('GEA','region'),('ReEDS','node')]:
    b=base(lvl,'AER'); rows.append((f'Cambium AER 2025\n({lab})',b.pct,b.pnw_pct,b.rest_pct_like,E[(E.level==lvl)&(E.metric=='AER')],'A'))
for lvl,lab in [('GEA','region'),('ReEDS','node')]:
    b=base(lvl,'SRMER'); rows.append((f'Cambium SRMER 2025\n({lab})',b.pct,b.pnw_pct,b.rest_pct_like,E[(E.level==lvl)&(E.metric=='SRMER')],'S'))
for lvl,lab in [('GEA','region'),('ReEDS','node')]:
    b=base(lvl,'LRMER'); rows.append((f'Cambium LRMER 20-yr\n({lab})',b.pct,b.pnw_pct,b.rest_pct_like,E[(E.level==lvl)&(E.metric=='LRMER')],'L'))
fig,ax=plt.subplots(1,2,figsize=(6.89,3.6),sharey=True,gridspec_kw={'width_ratios':[1.3,1]})
y=np.arange(len(rows))[::-1]
a=ax[0]
for yi,(lab,nat,pnw,rest,env,f) in zip(y,rows):
    a.plot([pnw,rest],[yi,yi],color='0.78',lw=1,zorder=1)
    a.scatter(pnw,yi,marker='v',s=22,color=C[5],zorder=3,label='Pacific Northwest vs national' if yi==y[0] else None)
    a.scatter(rest,yi,marker='^',s=22,color=C[1],zorder=3,label='Rest of US vs ex-PNW benchmark' if yi==y[0] else None)
    a.scatter(nat,yi,marker='o',s=28,color='k',zorder=4,label='All HDC load vs national' if yi==y[0] else None)
a.axvline(0,color='0.3',lw=0.6,ls='--'); a.set_yticks(y); a.set_yticklabels([r[0] for r in rows],fontsize=6.5)
a.set_xlabel('Difference from benchmark (%)'); a.set_xlim(-100,20)
for yy in [y[1]-0.5,y[3]-0.5,y[5]-0.5]: a.axhline(yy,color='0.88',lw=0.5)
a.legend(loc='upper left',bbox_to_anchor=(0,-0.16),ncol=2,fontsize=6.3,frameon=False); a.text(-0.02,1.02,'a',transform=a.transAxes,fontweight='bold',fontsize=9)
b=ax[1]; rng=np.random.default_rng(1)
cols={'A':C[0],'S':C[4],'L':C[2]}
for yi,(lab,nat,pnw,rest,env,f) in zip(y,rows):
    if env is None: b.scatter(nat,yi,marker='o',s=18,color=cols[f],edgecolor='k',lw=0.4,zorder=3)
    elif len(env)<=2:
        v=env.pct.values; b.scatter(v,[yi]*len(v),marker='o',s=18,color=cols[f],edgecolor='k',lw=0.4,zorder=3)
        b.plot([v.min(),v.max()],[yi-0.38]*2,color='k',lw=0.8)
    else:
        v=env.pct.values; b.scatter(v,yi+rng.uniform(-0.25,0.25,len(v)),s=3,color=cols[f],alpha=0.35,lw=0,zorder=2)
        b.plot([v.min(),v.max()],[yi-0.38]*2,color='k',lw=0.8); b.scatter(nat,yi,marker='o',s=18,color='k',zorder=4)
Nm=pd.read_csv(f'{O}/node_mapping_sensitivity.csv'); alt=Nm[Nm.mapping.str.startswith(('VA','OH'))].aer_pct.values
b.scatter(alt,[y[3]]*len(alt),marker='D',s=16,facecolor='none',edgecolor='k',lw=0.7,zorder=5)
b.plot([alt.min(),alt.max()],[y[3]-0.38]*2,color='k',lw=0.8,ls='--')
b.axvline(R.iloc[0].pct,color='0.35',lw=0.8,ls=':'); b.text(R.iloc[0].pct,y[0]+0.55,'published\n−9.8%',ha='center',fontsize=6,color='0.25')
from matplotlib.lines import Line2D
b.legend(handles=[Line2D([],[],marker='o',ls='',color=C[0],label='Average rate'),Line2D([],[],marker='o',ls='',color=C[4],label='SRMER'),Line2D([],[],marker='o',ls='',color=C[2],label='LRMER'),Line2D([],[],marker='o',ls='',color='k',label='Reference spec.'),Line2D([],[],color='k',lw=0.8,label='Envelope range'),Line2D([],[],marker='D',ls='--',color='k',mfc='none',lw=0.8,label='Alt. VA/OH node')],loc='upper left',bbox_to_anchor=(0,-0.16),ncol=3,fontsize=5.8,frameon=False,markerscale=0.8,handlelength=1.6,columnspacing=0.8)
b.axvline(0,color='0.3',lw=0.6,ls='--'); b.set_xlim(-30,9); b.set_xlabel('All HDC load vs national (%)')
for yy in [y[1]-0.5,y[3]-0.5,y[5]-0.5]: b.axhline(yy,color='0.88',lw=0.5)
b.text(-0.02,1.02,'b',transform=b.transAxes,fontweight='bold',fontsize=9)
fig.tight_layout(); [fig.savefig(f'{OF}/fig1.{e}',dpi=600) for e in ('pdf','png','svg')]
# Fig 2
st=pd.read_csv(f'{D}/moesm6/state_summary_central_total_output.csv').set_index('STUSPS'); w=st.electricity_twh
rb=pd.read_pickle(INT/'camba.pkl'); nat=pd.read_pickle(INT/'camnat.pkl')
RB={'VA':'p99','OH':'p112','PA':'z122','IL':'p80','IA':'p70','NE':'p41','OK':'p51','TX':'p63','AL':'p89','TN':'p92','GA':'p94','SC':'p96','NC':'p97','NV':'p13','UT':'p25','WY':'p24','NM':'p31','CA':'p9','CO':'p33','NY':'p127','AZ':'p28','OR':'p5','WA':'p4'}
q=rb[(rb.scenario=='MidCase')&(rb.t==2025)].set_index('r'); n25=nat[(nat.scenario=='MidCase')&(nat.t==2025)].iloc[0]
N=pd.DataFrame(index=w.index,data={'TWh':w.values,'node':[RB[s] for s in w.index],'AER':[q.loc[RB[s],'aer_load_co2_c'] for s in w.index],'SRMER':[q.loc[RB[s],'srmer_co2_c'] for s in w.index]})
N['AERp']=100*(N.AER/n25.aer_load_co2_c-1); N['SRp']=100*(N.SRMER/n25.srmer_co2_c-1); N.to_csv(f'{O}/fig2a_nodes.csv')
fig,ax=plt.subplots(1,2,figsize=(6.89,3.0))
a=ax[0]
for s,r in N.iterrows():
    pn=s in('OR','WA'); a.scatter(r.AERp,r.SRp,s=6+r.TWh*9,facecolor=C[5] if pn else 'none',edgecolor='k',lw=0.6,zorder=3)
    lo={'VA':(-14,22),'AZ':(8,10),'IL':(-4,-14),'NY':(-18,-12),'SC':(8,-12),'OH':(-8,12),'UT':(-14,8),'CO':(6,3),'WY':(6,3),'TN':(6,3),'PA':(-14,6),'GA':(6,-9),'CA':(-6,-12),'NV':(6,3),'IA':(10,0),'NM':(8,-11),'OK':(-18,6),'NE':(8,4),'OR':(9,5),'WA':(7,-9),'TX':(8,-7),'AL':(7,4),'NC':(6,5)}
    a.annotate(f'{s}',(r.AERp,r.SRp),xytext=lo.get(s,(4,2)),textcoords='offset points',fontsize=6,arrowprops=dict(arrowstyle='-',lw=0.35,color='0.55',shrinkA=0,shrinkB=2))
a.axhline(0,color='0.3',lw=0.6,ls='--'); a.axvline(0,color='0.3',lw=0.6,ls='--'); a.set_xlim(-108,155); a.set_ylim(-40,52); a.set_xlabel('Average load rate vs national (%)'); a.set_ylabel('Short-run marginal rate vs national (%)')
a.text(-0.02,1.02,'a',transform=a.transAxes,fontweight='bold',fontsize=9)
b=ax[1]; ba=pd.read_csv(f'{D}/moesm6/ba_summary_central_total_output.csv').set_index('region_B_1'); o={}
for f in glob.glob(f'{D}/oge/*.csv'):
    k=f.split('_')[-1][:-4].upper(); o[k]=pd.read_csv(f).iloc[0].consumed_co2_rate_lb_per_mwh_for_electricity_adjusted*L
off={'CISO':(6,2),'PACW':(6,-6),'BPAT':(6,-4)}
for k,v in o.items():
    x=ba.ci_g_per_kwh[k]; big=v/x>1.15
    b.scatter(x,v,s=6+ba.electricity_twh[k]*4,marker='s' if big else 'o',facecolor='0.35' if big else 'none',edgecolor='k',lw=0.6,zorder=3)
    if not (280<=x<=345): b.annotate(k,(x,v),xytext=off.get(k,(5,-2)),textcoords='offset points',fontsize=6)
b.plot([0,700],[0,700],color='0.5',lw=0.6,ls='--'); b.set_xlim(0,700); b.set_ylim(0,700)
b.set_xlabel('eGRID generation basis (g CO$_2$ kWh$^{-1}$)'); b.set_ylabel('OGE consumption basis (g CO$_2$ kWh$^{-1}$)')
ins=b.inset_axes([0.56,0.07,0.41,0.36])
for k,v in o.items():
    x=ba.ci_g_per_kwh[k]
    if 280<=x<=345:
        ins.scatter(x,v,s=6+ba.electricity_twh[k]*4,marker='o',facecolor='none',edgecolor='k',lw=0.6)
        ins.annotate(k,(x,v),xytext={'PJM':(8,-9),'ERCO':(6,5),'NEVP':(-26,-2),'TVA':(6,-2)}.get(k,(4,2)),textcoords='offset points',fontsize=5.5)
ins.plot([0,700],[0,700],color='0.5',lw=0.5,ls='--'); ins.set_xlim(282,355); ins.set_ylim(295,345); ins.tick_params(labelsize=5.5,length=2)
b.indicate_inset_zoom(ins,edgecolor='0.5',lw=0.5)
def size_legend(axis,loc):
    h=[axis.scatter([],[],s=6+t*fac,facecolor='none',edgecolor='k',lw=0.6) for t in (1,5,20)]
    axis.legend(h,['1 TWh','5 TWh','20 TWh'],loc=loc,fontsize=5.8,frameon=False,scatterpoints=1,labelspacing=1.1,borderpad=0.6,title='HDC load',title_fontsize=5.8)
fac=4; size_legend(b,'upper left')
b.text(-0.02,1.02,'b',transform=b.transAxes,fontweight='bold',fontsize=9)
fac=9; size_legend(a,'lower right')
fig.tight_layout(); [fig.savefig(f'{OF}/fig2.{e}',dpi=600) for e in ('pdf','png','svg')]
print(N.round(1).to_string())
