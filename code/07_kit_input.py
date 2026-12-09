import os,json,shutil,hashlib,pandas as pd,numpy as np
R=os.environ['PROJECT_ROOT'].rstrip('/');O=f'{R}/kit_input';KIT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'kit')
P=pd.read_csv(f'{R}/data/panel_WAIST_2019_2024.csv',encoding='utf-8-sig',dtype={'sigungu_cd':str},float_precision='round_trip');M=pd.read_csv(f'{R}/spec/model_list_WAIST.csv',encoding='utf-8-sig',float_precision='round_trip')
A=pd.read_csv(os.environ['AREA_MAP'],dtype={'sigungu_cd':str});P=P.drop(columns=['time']).merge(A[['sigungu_cd','area']],on='sigungu_cd',validate='many_to_one');assert len(P)==1374 and P.area.nunique()==229
P['off_bin']=np.log(P.E_std/(P.offset-P.E_std));assert np.isfinite(P.off_bin).all()
ST={'bym2+rw1+iid_year':'main','rw1+iid_year':'nospatial','bym2+rw1+iid_year+KH_I':'typeI','bym2+rw1+iid_year+KH_II':'KH2','bym2+rw1+iid_year+KH_III':'KH3','bym2+rw1+iid_year+KH_IV':'KH4'}
NO={'K_icar_iid':'kit icar has no area iid, so it differs from the fixed formula','X_edu_observed2020':'kit has no BYM2 without time terms'}
G={'main':('','main'),'likelihood':('','comparison_likelihood'),'structure':('structure','structure'),'A':('A','sensitivity'),'B_leave_one_out':('B_leave_one_out','alternative'),'B_single':('B_single','alternative'),'B_forced':('','alternative'),'lag':('','sensitivity'),'within_between':('','alternative'),'negative_control':('','negative_control')}
rows={};L=[];skip=[]
for m in M.itertuples():
    if m.model_id in NO:skip.append(dict(model_id=m.model_id,group=m.group,reason=NO[m.model_id],in_A=m.in_denominator_A));continue
    t=m.terms.split('|');d=P.query(m.row_rule.split(' & terms')[0]);d=d[d[t].notna().all(axis=1)].sort_values(['sigungu_cd','year']);assert len(d)==m.n_rows
    assert hashlib.sha256('\n'.join(d.sigungu_cd+'_'+d.year.astype(str)).encode()).hexdigest()==m.rows_sha256,m.model_id
    c=rows.setdefault(m.rows_sha256,'r_all' if len(d)==1374 else 'r_'+m.model_id);P[c]=P.index.isin(d.index).astype(int);b=m.family in('binomial','betabinomial');g,role=G[m.group]
    L.append(dict(id=m.model_id,batch=m.group,group=g,role=role,family=m.family,y='cases',ecol='' if b else m.E_col,ntcol='offset' if b else '',offcol='off_bin' if b else '',vars=';'.join(t),struct=ST[m.structure],graph='g593',rows=c,cpo=int(m.group=='main'),need_waic=int(m.group in('main','likelihood','structure')),timeout=0,note=''))
K=pd.DataFrame(L);v=K.vars[0].split(';');gd={g:int(n) for g,n in K[K.group!=''].groupby('group').size().items()}
P.sort_values(['year','area']).to_csv(f'{O}/panel.csv',index=False,encoding='utf-8');K.to_csv(f'{O}/models.csv',index=False,encoding='utf-8');pd.DataFrame(skip).to_csv(f'{O}/not_run.csv',index=False,encoding='utf-8-sig')
shutil.copyfile(os.environ['AREA_MAP'],f'{O}/area_map_229.csv');shutil.copyfile(f'{KIT}/graph_593.graph',f'{O}/graph_593.graph')
json.dump(dict(main_set='main',mock=False,panel='panel.csv',models='models.csv',area_map='area_map_229.csv',graphs={'g593':'graph_593.graph'},n_area=229,year_start=2019,n_time=6,base_rows='r_all',base_n_rows=1374,main_id='M01_main',hyp_vars=v[:9],control_vars=v[9:],group_denominators=gd,criteria=dict(credible_same_min=[75,100],same_direction_min=[75,100]),extra_files=['not_run.csv','grade.py']),open(f'{O}/config.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('converted',len(K),'not run',len(skip),'groups',gd,'| education A denominator',int(K[K.group=='A'].vars.str.split(';').map(lambda x:'z_university_graduate_share' in x).sum()))
pr=M[M.row_rule.str.contains('2019|2024|<=|>=')&(M.n_rows<1374)&~M.row_rule.str.contains('sigungu|village|2020,')];print('sub-periods dropping an end year:',pr[['model_id','n_rows','in_denominator_A']].values.tolist())
