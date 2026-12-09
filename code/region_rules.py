K=pd.read_csv(os.environ['DISTRICT_CODES'],dtype=str);K['key']=K.key.map(N);cd=K.set_index('key').sigungu_cd.to_dict()
SH={'서울':'서울시','부산':'부산시','대구':'대구시','인천':'인천시','광주':'광주시','대전':'대전시','울산':'울산시','경기':'경기도','강원':'강원도','충북':'충청북도','충남':'충청남도','전북':'전라북도','전남':'전라남도','경북':'경상북도','경남':'경상남도','제주':'제주도','세종':'세종시'}
CITY=['고양시','성남시','수원시','안산시','안양시','용인시','부천시','청주시','천안시','전주시','포항시','창원시','화성시']
OLD={'경기도|여주군':'경기도|여주시','충청남도|당진군':'충청남도|당진시','인천시|남구':'인천시|미추홀구','경상북도|군위군':'대구시|군위군','충청북도|청원군':'충청북도|청주시','충청남도|연기군':'세종시|세종시'}
def region(d):
    hd={c[10]:n for c,n in d[['C1','n']].drop_duplicates().values if len(c)==12 and n in SH};nat=d[(d.C1.str.len()==12)&(d.n.isin(['계','전국','합계']))].groupby('year').v.first();o=[]
    for c,n in d[['C1','n']].drop_duplicates().values:
        if n=='세종':o.append((c,n,'29010','시군구'));continue
        if len(c)==12 or n in('계','전국','합계'):continue
        sd='경기도' if n in('여주시','여주군') else SH.get(hd.get(c[10].upper()) if len(c)>10 else None);hit=None
        if sd:
            for x in CITY:
                if n.startswith(x) and n!=x and n.endswith('구'):hit=(cd.get(f'{sd}|{x}'),'일반구');break
            else:hit=(cd.get(OLD.get(f'{sd}|{n}',f'{sd}|{n}')),'cheongwon_merged' if n=='청원군' else '시군구')
        o.append((c,n,*(hit or (None,'province_unknown'))))
    m=pd.DataFrame(o,columns='C1 n t role'.split()).drop_duplicates(['C1','n']);return d.merge(m,on=['C1','n']),nat
