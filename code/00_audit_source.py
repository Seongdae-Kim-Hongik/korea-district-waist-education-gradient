import os,re,json,unicodedata as u,pandas as pd,numpy as np
D0=os.environ['SOURCE_DIR'];N=lambda s:re.sub(r'\s','',u.normalize('NFC',str(s)))
def ck(f):
    assert not os.stat(f).st_flags&0x40000000,('dataless',f);return f
d=pd.read_csv(ck(f'{D0}/DT_35007_N138.csv'),dtype=str);d['year']=d.PRD_DE.astype(int);d['n']=d.C1_NM.map(N)
print(d.C3.add(':'+d.C3_NM.map(N)).groupby(d.year).unique().map(len).to_dict())
for y in(2013,2018,2019,2024):print(y,sorted((d[d.year==y].C3+':'+d[d.year==y].C3_NM.map(N)).unique()))
print(d.groupby('year').LST_CHN_DE.unique().map(list).to_dict());print(d.C2_NM.unique())
w=d[(d.ITM_ID=='E01')&d.C3.isin(['C001','C0011'])];print('duplicates',w.duplicated(['year','C1','C2','C3']).sum())
print('12-digit codes',w[w.C1.str.len()==12][['C1','n']].drop_duplicates().values.tolist())
print('non-numeric',w[pd.to_numeric(w.DT.str.replace(',',''),errors='coerce').isna()][['year','n','C2_NM','C3','DT']].values.tolist()[:20])
for k in('창원','청주','세종','제주','서귀포','부천','군위','미추홀','여주'):
    print(k,w[w.n.str.contains(k)&w.year.between(2019,2024)&(w.C2=='B001')&(w.C3=='C001')].groupby(['C1','n']).year.agg(list).to_dict())
b=pd.read_csv(ck(f'{D0}/DT_35007_N139_national_long.csv'));print(b.age.unique().tolist(),b.sex.unique().tolist());print(b[['grp_code','grp']].drop_duplicates().values.tolist())
t=b[(b.age=='계')&(b.item=='인원')&(b.sex=='합계')].pivot(index='year',columns='grp',values='value');print(t.to_string())
