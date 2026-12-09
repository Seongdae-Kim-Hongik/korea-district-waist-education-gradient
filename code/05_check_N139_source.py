import os,json,pandas as pd
R=os.environ['N139_JSON_DIR'];L=pd.read_csv(os.environ['SOURCE_DIR'].rstrip('/')+'/DT_35007_N139_national_long.csv',encoding='utf-8-sig',dtype=str);L=L[L.year.between('2019','2024')]
rows=[];meta={}
for y in range(2019,2025):
    d=json.load(open(f'{R}/{y}.json',encoding='utf-8'));assert isinstance(d,list) and {r['TBL_ID'] for r in d}=={'DT_35007_N139'} and {r['PRD_DE'] for r in d}=={str(y)};meta[y]=(len(d),sorted({r['LST_CHN_DE'] for r in d}),sorted({(r['C3'],r['C3_NM']) for r in d}))
    rows+=[(str(y),r['C1'],r['C1_NM'],r['C2_NM'],r['C3'],r['C3_NM'],r['ITM_NM'],r['DT']) for r in d]
k=['year','age_code','age','sex','grp_code','grp','item'];O=pd.DataFrame(rows,columns=k+['raw']);assert not O.duplicated(k).any() and not L.duplicated(k).any()
z=O.merge(L,on=k,how='outer',indicator=True);z['a']=pd.to_numeric(z.raw.str.replace(',',''),errors='coerce');z['b']=pd.to_numeric(z.value,errors='coerce')
print('rows source/CSV',len(O),len(L),'| merge',z._merge.value_counts().to_dict(),'| numbers differ',int(((z.a!=z.b)&~(z.a.isna()&z.b.isna())).sum()),'| source non-numeric',int(z.a.isna().sum()))
w=z[z.grp_code.isin(['C001','C0011'])&(z['item']=='인원')&z.sex.isin(['남자','여자'])&(z.age!='계')];print('cells used for E (6 years x 2 sexes x 15 bands x 2 items = 360):',len(w),'same',int((w.a==w.b).sum()))
for y in meta:print(y,meta[y][0],meta[y][1])
print('items identical in all 6 years',len({str(v[2]) for v in meta.values()})==1)
