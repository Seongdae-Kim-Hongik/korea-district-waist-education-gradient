import os,re,unicodedata as u,pandas as pd
D0=os.environ['SOURCE_DIR'];O=os.environ['PROJECT_ROOT'].rstrip('/')+'/data';RC=os.environ['NHIS_SOURCE_DIR'];N=lambda s:re.sub(r'\s','',u.normalize('NFC',str(s)))
def ck(f):
    assert not os.stat(f).st_flags&0x40000000,('dataless',f);return f
P=pd.read_csv(f'{O}/panel_WAIST_2019_2024.csv',encoding='utf-8-sig',dtype={'sigungu_cd':str});P['key']=P.key.map(N)
d=pd.read_csv(ck(f'{D0}/DT_35007_N138.csv'),dtype=str);d['year']=d.PRD_DE.astype(int);d['n']=d.C1_NM.map(N);d['v']=pd.to_numeric(d.DT.str.replace(',',''));d=d[d.year.between(2019,2024)&(d.ITM_ID=='E01')&(d.C2=='B001')]
b=d[d.C1.str.startswith('15350AC400B')&d.n.isin(['강서구','연제구'])];print('N138 pairs',b.groupby(['C1','n']).year.nunique().to_dict())
m=pd.read_csv(ck(os.environ['CODE_MAP_REVIEW']),dtype=str);m['n']=m.n.map(N);print('crosswalk pairs',m[m.C1.str.startswith('15350AC400B')&m.n.isin(['강서구','연제구'])][['C1','n','t','src']].drop_duplicates().values.tolist())
bad=0
for g in('강서구','연제구'):
    for c3,col in(('C001','offset'),('C0011','cases')):
        r=b[(b.n==g)&(b.C3==c3)].set_index('year').v;p=P[P.key==f'부산시|{g}'].set_index('year')[col];assert len(r)==len(p)==6;bad+=int((r.sort_index()!=p.sort_index()).sum());print(g,col,r.sort_index().astype(int).tolist()==p.sort_index().astype(int).tolist(),p.sort_index().astype(int).tolist())
print('panel values differing from source table (by name) /24:',bad)
x=d[['C1','n']].drop_duplicates();y=m[['C1','n']].drop_duplicates();z=x.merge(y,on='C1',suffixes=('_138','_map'));w=z.groupby('C1').apply(lambda g:g.n_138.iloc[0] not in set(g.n_map));print('N138 codes whose name differs from the crosswalk:',z[z.C1.isin(w[w].index)].values.tolist())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'region_rules.py'),encoding='utf-8').read())
f=f'{RC}/DT_35007_N001_1.csv'
if os.stat(f).st_flags&0x40000000:print('N001_1 not available locally: no comparison')
else:
    q=pd.read_csv(f,dtype=str);q=q[(q.C2_NM.str.strip()=='합계')&(q.ITM_NM=='수검인원')];q=q.assign(year=q.PRD_DE.astype(int),n=q.C1_NM.map(N),v=pd.to_numeric(q.DT.str.replace(',',''),errors='coerce'));q=q[q.year.between(2019,2024)];assert not q.duplicated(['C1','year']).any()
    r,_=region(q[['C1','n','year','v']]);r=r[r.t.notna()&r.v.notna()];k=r.groupby(['t','year']).role.agg(set);both=[i for i,s in k.items() if '일반구' in s and '시군구' in s];r=r[~(pd.MultiIndex.from_frame(r[['t','year']]).isin(both)&(r.role=='일반구'))]
    c=P[['sigungu_cd','key','year','offset']].merge(r.groupby(['t','year']).v.sum().reset_index().rename(columns={'t':'sigungu_cd'}),on=['sigungu_cd','year'],how='left');c['rel']=(c.offset/c.v-1).abs()
    print('N001_1 cells compared',int(c.v.notna().sum()),'same',int((c.offset==c.v).sum()),'max relative diff',float(c.rel.max()));print('over 1%',c[c.rel>.01][['key','year','offset','v']].values.tolist()[:12]);print(c[c.key.isin(['부산시|강서구','부산시|연제구'])&(c.year==2019)].values.tolist())
    x=c[c.offset!=c.v];print('differing cells by year',x.groupby('year').size().to_dict(),'| over 1%',c[c.rel>.01].groupby('year').size().to_dict(),'| total difference by year (N138-N001_1)',(c.groupby('year').offset.sum()-c.groupby('year').v.sum()).astype(int).to_dict())
    print('largest differences',c.sort_values('rel',ascending=False)[['key','year','offset','v','rel']].head(6).round(4).values.tolist());print('max relative diff excluding 2020',float(c[c.year!=2020].rel.max()))
