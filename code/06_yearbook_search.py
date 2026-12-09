import os,re,unicodedata as u
R=os.environ['YEARBOOK_TEXT_DIR']
for y in range(2019,2025):
    pg=u.normalize('NFC',open(f'{R}/{y}.txt',encoding='utf-8',errors='replace').read()).split('\f');print(f'##### {y}: {len(pg)} pages, {sum(map(len,pg))} characters')
    for tag,rx,n in(('cutoff',r'(허리둘레|복부비만)[^\n]{0,90}(90|85)|(90|85) ?(cm|㎝)',6),('compilation',r'발췌|추출기준|작성기준|집계기준|산출기준|자료기준',8),('military',r'군인|군부대|현역|병사|의료급여수급권자[^\n]{0,30}포함',5),('metabolic',r'대사증후군[^\n]{0,60}(대상|제외|포함|수검자|정의|기준)',5)):
        k=0;seen=set()
        for i,p in enumerate(pg,1):
            for l in p.split('\n'):
                t=re.sub(r'\s+',' ',l).strip()
                if k<n and re.search(rx,t) and t not in seen:seen.add(t);k+=1;print(f'[{tag}] p{i}: {t[:230]}')
