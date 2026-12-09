import os,re,io,json,unicodedata as u,pandas as pd,numpy as np
D0=os.environ['SOURCE_DIR'];O=os.environ['PROJECT_ROOT'].rstrip('/')+'/data';N=lambda s:re.sub(r'\s','',u.normalize('NFC',str(s)));Y=list(range(2019,2025));SX=['남자','여자']
def ck(f):
    assert not os.stat(f).st_flags&0x40000000,('dataless',f);return f
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'region_rules.py'),encoding='utf-8').read())
d=pd.read_csv(ck(f'{D0}/DT_35007_N138.csv'),dtype=str);d=d[(d.ITM_ID=='E01')&d.C3.isin(['C001','C0011'])];d=d.assign(year=d.PRD_DE.astype(int),n=d.C1_NM.map(N),v=pd.to_numeric(d.DT.str.replace(',','')),dash=d.DT.eq('-'),sex=d.C2_NM.str.strip());d=d[d.year.isin(Y)]
NT=pd.read_csv(ck(f'{D0}/DT_35007_N139_national_long.csv'));NT=NT[NT.year.isin(Y)]
I=pd.DataFrame(json.load(open(ck(f'{D0}/DT_35007_N137_official_data.json'),encoding='utf-8')));I['v']=pd.to_numeric(I.DT,errors='coerce');I=I[I.ITM_NM.eq('인원')]
S={};chk=[];mp=[]
for (sx,c3),g in d.groupby(['sex','C3']):
    x,nat=region(g[['C1','n','year','v','dash']]);un=x[x.t.isna()];assert un.n.isin(['계','전국','합계']).all() or (un.C1.str.len()==12).all(),un.n.unique()
    x=x[x.t.notna()];r=x.groupby(['t','year']).role.agg(set);both=[i for i,s in r.items() if '일반구' in s and '시군구' in s];x=x[~(pd.MultiIndex.from_frame(x[['t','year']]).isin(both)&(x.role=='일반구'))]
    if sx=='합계' and c3=='C001':mp=x.groupby(['t','year']).agg(codes=('C1',lambda s:'+'.join(sorted(s))),roles=('role',lambda s:'+'.join(sorted(set(s)))),n_codes=('C1','size')).reset_index();print('city+gu overlap',len(both),both[:4])
    S[sx,c3]=x.groupby(['t','year']).v.sum()
    pv=g[(g.C1.str.len()==12)&(g.n!='계')].groupby('year').v.sum()
    for y in Y:
        a=int(S[sx,c3].xs(y,level='year').sum());n9=NT[(NT.year==y)&(NT.age=='계')&(NT.sex==sx)&(NT.grp_code==c3)&(NT.item=='인원')].value.item();n7=I[(I.PRD_DE==str(y))&(I.C1=='A001')&(I.C2_NM==sx)&(I.C3_NM.map(N)=={'C001':'수검자수','C0011':'복부비만'}[c3])].v
        chk.append((y,sx,c3,a,int(pv[y]),int(nat[y]),int(n9),int(n7.iloc[0]) if len(n7)==1 else None))
C=pd.DataFrame(chk,columns='year sex item district province N138_total N139_total N137_total'.split());C.to_csv(f'{O}/check_national_totals.csv',index=False)
for k in('province','N138_total','N139_total','N137_total'):print('national check',k,'match',int((C.district==C[k]).sum()),'/',len(C),'missing',int(C[k].isna().sum()))
B=pd.DataFrame(S);B.columns=[f'{a}_{b}' for a,b in B.columns];B=B.reset_index();P=K[['sigungu_cd','key','fbd_region']].merge(pd.DataFrame({'year':Y}),how='cross').merge(B.rename(columns={'t':'sigungu_cd'}),on=['sigungu_cd','year'],how='left',validate='one_to_one').merge(mp.rename(columns={'t':'sigungu_cd'}),on=['sigungu_cd','year'],how='left')
v=[c for c in P if c.startswith(('합계_','남자_','여자_'))];print('rows',len(P),'districts',P.sigungu_cd.nunique(),'blank',int(P[v].isna().sum().sum()),'0',int((P[v]==0).sum().sum()),'male+female!=total',int((P['남자_C001']+P['여자_C001']!=P['합계_C001']).sum()+(P['남자_C0011']+P['여자_C0011']!=P['합계_C0011']).sum()),'numerator>denominator',int((P['합계_C0011']>P['합계_C001']).sum()))
P['cases']=P['합계_C0011'];P['offset']=P['합계_C001']
bk=['0-19']+[f'{i}-{i+4}' for i in range(20,85,5)]+['85+'];f=lambda a:{'19세이하':'0-19','85세이상':'85+'}.get(N(a),N(a).replace('세','').replace('~','-') if '~' in N(a) else None)
M=NT[(NT['item']=='인원')&NT.sex.isin(SX)].copy();M['band']=M.age.map(f);tt=M[M.age=='계'].set_index(['year','sex','grp_code']).value;M=M[M.band.notna()]
EX=M[M.grp_code=='C001'].pivot(index=['year','sex'],columns='band',values='value')[bk];CA=M[M.grp_code=='C0011'].pivot(index=['year','sex'],columns='band',values='value')[bk]
print('age bands',len(bk),'blank',int(EX.isna().sum().sum()+CA.isna().sum().sum()),'max diff sum of ages vs total',float((EX.sum(1)-tt.xs('C001',level=2)).abs().max()),float((CA.sum(1)-tt.xs('C0011',level=2)).abs().max()))
R=NT[(NT['item']=='비율')&NT.sex.isin(SX)&(NT.grp_code=='C0011')].copy();R['band']=R.age.map(f);R=R[R.band.notna()].set_index(['year','sex','band']).value;q=(CA/EX*100).stack();z=(q-R.reindex(q.index)).abs();print('national sex-by-age rate cells checked against published',int(z.notna().sum()),'over rounding 0.051',int((z>0.0501).sum()),'max',round(float(z.max()),4))
G=pd.read_csv(ck(os.environ['AGE_SEX_POP']),dtype={'t':str});G=G[G.year.isin(Y)]
assert len(G)==229*6*2 and not G.duplicated(['t','year','sex']).any() and G.notna().all().all()
IX=pd.MultiIndex.from_frame(P[['sigungu_cd','year']])
def mkE(young):
    Q=G.copy();Q['0-19']=Q[young].sum(axis=1);Q=Q.set_index(['t','year','sex'])[bk];NP=Q.groupby(['year','sex']).sum();tot=np.zeros(len(P))
    for s in SX:
        a=Q.xs(s,level='sex').loc[IX];yy=P.year.values;e=a.to_numpy()*(EX/NP).xs(s,level='sex').loc[yy].to_numpy();e*=(P[f'{s}_C001'].to_numpy()/e.sum(1))[:,None];tot+=(e*(CA/EX).xs(s,level='sex').loc[yy].to_numpy()).sum(1)
    t=pd.Series(tot);sc=P.groupby('year').cases.sum()/t.groupby(P.year.values).sum();print('rescaling factor by year',sc.round(6).to_dict());return t.values*P.year.map(sc).values
P['E_std']=mkE(['0-4','5-9','10-14','15-19']);P['E_std_15_19']=mkE(['15-19']);P['E_crude']=P.offset*P.year.map(P.groupby('year').cases.sum()/P.groupby('year').offset.sum())
print('max relative diff vs 15-19 variant',float((P.E_std_15_19/P.E_std-1).abs().max()),'| max |sum E - sum cases|',float((P.groupby('year').E_std.sum()-P.groupby('year').cases.sum()).abs().max()))
P.to_csv(f'{O}/WAIST_outcome_denominator_E_2019_2024.csv',index=False,encoding='utf-8-sig')
print('N137 items',I[['C3','C3_NM']].drop_duplicates().values.tolist())
f_=os.environ.get('REFERENCE_E','')
if not f_ or os.stat(f_).st_flags&0x40000000:print('reference E file not given or dataless: no comparison')
else:
    o=pd.read_csv(f_,encoding='utf-8-sig');o['k']=o.fbd_region.map(N);p=P.assign(k=P.fbd_region.map(N));z=p.merge(o,on=['k','year'],how='outer',suffixes=('','_o'),indicator=True);print('reference panel check',z._merge.value_counts().to_dict());b=z[z._merge=='both']
    for c in('cases','offset','E_std','E_crude'):
        r=(b[c]/b[c+'_o']-1).abs();print(c,'cells differing (1e-6)',int((r>1e-6).sum()),'max relative diff',float(r.max()),b.loc[r>1e-6,['key','year']].value_counts().head(0).to_dict(),b.loc[r>1e-6].key.value_counts().head(6).to_dict())
print(P.groupby('year')[['cases','offset']].sum().assign(p=lambda x:x.cases/x.offset*100).round(2).to_string())
for k in('창원','청주','세종','제주시','서귀포','부천','군위'):print(k,P[P.key.map(N).str.contains(k)][['year','n_codes','roles','cases','offset']].values.tolist())
