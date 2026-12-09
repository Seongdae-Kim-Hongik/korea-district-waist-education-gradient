import os,hashlib,pandas as pd,numpy as np
R=os.environ['PROJECT_ROOT'].rstrip('/');B=pd.read_csv(f'{R}/data/WAIST_outcome_denominator_E_2019_2024.csv',encoding='utf-8-sig',dtype={'sigungu_cd':str});C=pd.read_csv(f'{R}/data/covariates_2019_2024.csv',encoding='utf-8-sig',dtype={'sigungu_cd':str})
F=['urban_population_share','physicians_per_1000','sex_ratio','fiscal_autonomy','pop80_share'];ED='university_graduate_share'
HY=[ED,'general_recipient_rate','walking_rate','moderate_pa_rate','public_sport_fac_per100k','village_sport_fac_per100k','smoking_rate','high_risk_drinking','screening_uptake'];TV=HY[1:]
NC=['hit_and_run_rate','fires_per_10000','traffic_culture_index'];EV=['university_graduate_share_fixed2015','university_level_share_incl_enrolled','university_graduate_share_each'];MV=HY+F
P=B[['sigungu_cd','key','fbd_region','year','cases','offset','E_std','E_crude']].merge(C.drop(columns=['key']),on=['sigungu_cd','year'],validate='one_to_one');assert len(P)==1374
for v in MV+NC+EV:P['z_'+v]=(P[v]-P[v].mean())/P[v].std(ddof=1)
P=P.sort_values(['sigungu_cd','year']).reset_index(drop=True)
for v in MV:P['lag1_'+v]=P.groupby('sigungu_cd')['z_'+v].shift(1)
for v in TV:P['b_'+v]=P.groupby('sigungu_cd')['z_'+v].transform('mean');P['w_'+v]=P['z_'+v]-P['b_'+v]
fl=pd.read_csv(os.environ['COVARIATE_FLAGS'],dtype={'sigungu_cd':str});fl=fl[(fl.variable=='village_sport_fac_per100k')&fl.flag.str.startswith('보간')];s=set(zip(fl.sigungu_cd,fl.year));P['village_interp']=[int(k in s) for k in zip(P.sigungu_cd,P.year)];P['time']=P.year-2018
JJ=sorted(P[P.key.str.contains('제주시|서귀포')].sigungu_cd.unique());GW=sorted(P[P.key.str.contains('군위')].sigungu_cd.unique());assert len(JJ)==2 and len(GW)==1
P.to_csv(f'{R}/data/panel_WAIST_2019_2024.csv',index=False,encoding='utf-8-sig')
z=lambda a:['z_'+x for x in a];L=[]
ST='bym2+rw1+iid_year'
def add(i,grp,terms=None,fam='nbinomial',E='E_std',row='year>0',st=ST,cmp=0,den=0,note=''):
    t=z(MV) if terms is None else terms;d=P.query(row);ok=d[t].notna().all(axis=1);d=d[ok];assert d[t].std().gt(0).all(),(i,t)
    L.append(dict(model_id=i,group=grp,family=fam,comparison_likelihood=cmp,E_col=E,structure=st,row_rule=row+(' & terms non-missing' if not ok.all() else ''),n_rows=len(d),rows_sha256=hashlib.sha256('\n'.join(d.sigungu_cd+'_'+d.year.astype(str)).encode()).hexdigest(),n_terms=len(t),terms='|'.join(t),in_denominator_A=den,note=note))
add('M01_main','main',note='save CPO/PIT for predictive checks with the first fit')
for f in('poisson','binomial','betabinomial'):add('L_'+f,'likelihood',fam=f,cmp=1,note='record and continue if it fails'+('' if f=='poisson' else '; Ntrials=offset, offset logit(E_std/offset), effects reported separately as OR'))
for i,st in(('K_nospatial','rw1+iid_year'),('K_icar_iid','besag+iid_area+rw1+iid_year'),('K_typeI',ST+'+KH_I'),('K_typeII',ST+'+KH_II'),('K_typeIII',ST+'+KH_III'),('K_typeIV',ST+'+KH_IV')):add(i,'structure',st=st)
add('A_crudeE','A',E='E_crude',den=1)
for v in EV:add('A_edu_'+v.split('share_')[-1],'A',z([v]+MV[1:]),den=1,note='alternative education definition (not in the denominator for the education variable)')
for y in range(2019,2025):add(f'A_drop{y}','A',row=f'year!={y}',den=1)
add('A_2019_2021','A',row='year<=2021',den=1);add('A_2022_2024','A',row='year>=2022',den=1);add('A_drop2020_2021','A',row='year not in [2020,2021]',den=1)
add('A_dropJeju','A',row=f'sigungu_cd not in {JJ}',den=1,note='two cities whose fiscal autonomy is the province value');add('A_dropSejong','A',row="sigungu_cd!='29010'",den=1);add('A_dropGunwi','A',row=f'sigungu_cd not in {GW}',den=1,note='province changed in 2023');add('A_dropVillageInterp','A',row='village_interp==0',den=1)
for v in HY:add('B_without_'+v,'B_leave_one_out',z([x for x in MV if x!=v]))
for v in HY:add('B_single_'+v,'B_single',z([v]+F))
add('B_forced_only','B_forced',z(F))
add('X_lag1','lag',['lag1_'+v for v in MV],row='year>=2020',note='compare with A_drop2019, which has the same rows');add('X_edu_observed2020','education_observed',row='year==2020',st='bym2',note='education census year only, no time terms')
add('X_within_between','within_between',z([ED]+F)+['b_'+v for v in TV]+['w_'+v for v in TV])
for v in NC:add('N_'+v,'negative_control',z(MV+[v]),note='negative control added to the main model')
M=pd.DataFrame(L);assert M.model_id.is_unique and not M.duplicated(['family','E_col','structure','rows_sha256','terms']).any();M.to_csv(f'{R}/spec/model_list_WAIST.csv',index=False,encoding='utf-8-sig')
D=pd.DataFrame([dict(variable=v,n_A=int(sum('z_'+v in t.split('|') for t in M[M.in_denominator_A==1].terms)),n_leave_one_out=int(sum('z_'+v in t.split('|') for t in M[M.group=='B_leave_one_out'].terms)),n_single=1,n_structure=int((M.group=='structure').sum())) for v in HY]);D.to_csv(f'{R}/spec/denominators_WAIST.csv',index=False)
print(len(M),M.group.value_counts().to_dict());print(M.n_rows.value_counts().to_dict());print(M[M.n_rows!=1374][['model_id','n_rows']].values.tolist());print(D.to_string(index=False))
def vif(t,d):X=d[t].dropna();return np.diag(np.linalg.inv(np.corrcoef(X.T.values)))
vv=[]
for m in M.itertuples():
    t=m.terms.split('|');q=vif(t,P.query(m.row_rule.split(' & terms')[0]));vv.append((m.model_id,t[int(np.argmax(q))],round(float(q.max()),2)))
V=pd.DataFrame(vv,columns='model_id max_term max_vif'.split());V.to_csv(f'{R}/spec/max_VIF_by_model.csv',index=False);print('VIF>10',V[V.max_vif>10].values.tolist())
