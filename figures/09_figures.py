import os,pandas as pd,numpy as np,geopandas as gpd,matplotlib
matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
from mpl_toolkits.axes_grid1.inset_locator import inset_axes
R=os.environ['FIT_DIR'];O=os.environ['FIG_DIR']
plt.rcParams.update({'font.family':'Arial','font.size':9})
P=pd.read_csv(f'{R}/panel.csv',dtype={'sigungu_cd':str});assert len(P)==1374
S=gpd.read_file(os.environ['BOUNDARY_SHP'])
g=P.groupby('sigungu_cd').agg(o=('cases','sum'),e=('E_std','sum')).reset_index();g['ratio']=g.o/g.e
ed=P[P.year==2020][['sigungu_cd','university_graduate_share']]
M=S.merge(g,on='sigungu_cd',validate='one_to_one').merge(ed,on='sigungu_cd',validate='one_to_one');assert len(M)==229
g.to_csv(f'{O}/fig1_data_ratio.csv',index=False)
def arrow(ax):
    ax.annotate('N',xy=(.93,.97),xytext=(.93,.82),xycoords='axes fraction',ha='center',va='center',fontsize=27,fontweight='bold',arrowprops=dict(facecolor='black',width=6,headwidth=18))
def panel(ax,col,cmap,norm,lab,letter):
    M.plot(column=col,cmap=cmap,norm=norm,ax=ax,edgecolor='white',linewidth=.15)
    ax.set_axis_off();arrow(ax);ax.text(-.02,1.0,letter,transform=ax.transAxes,fontsize=22,fontweight='bold',va='top')
    sm=plt.cm.ScalarMappable(cmap=cmap,norm=norm);cb=plt.colorbar(sm,ax=ax,orientation='horizontal',fraction=.04,pad=.02);cb.set_label(lab)
    ia=inset_axes(ax,width='34%',height='34%',loc='lower right',borderpad=.3);cap=M[M.sigungu_cd.str[:2].isin(['11','23','31'])&~M.sigungu_cd.isin(['23310','23320'])]
    cap.plot(column=col,cmap=cmap,norm=norm,ax=ia,edgecolor='white',linewidth=.15);ia.set_xticks([]);ia.set_yticks([]);ia.set_title('Capital region',fontsize=7)
f,ax=plt.subplots(1,2,figsize=(10,6.4))
lo,hi=M.ratio.min(),M.ratio.max();panel(ax[0],'ratio','RdBu_r',TwoSlopeNorm(1,lo,hi),'Observed/expected abdominal obesity, 2019–2024','A')
panel(ax[1],'university_graduate_share','viridis',plt.Normalize(M.university_graduate_share.min(),M.university_graduate_share.max()),'University graduate share, 2020 (%)','B')
plt.tight_layout();[f.savefig(f'{O}/Figure1.{x}',bbox_inches='tight',dpi=600 if x=='tif' else 300,**({'pil_kwargs':{'compression':'tiff_lzw'}} if x=='tif' else {})) for x in('png','tif','pdf')];plt.close()
C=pd.read_csv(f'{R}/summary/coefficients_by_model.csv',encoding='utf-8-sig')
NM={'university_graduate_share':'University graduate share','general_recipient_rate':'General recipient rate','walking_rate':'Walking','moderate_pa_rate':'Moderate physical activity','public_sport_fac_per100k':'Public sports facilities','village_sport_fac_per100k':'Village sports facilities','smoking_rate':'Current smoking','high_risk_drinking':'High-risk drinking','screening_uptake':'Screening uptake','urban_population_share':'Urban population share','physicians_per_1000':'Physicians','sex_ratio':'Sex ratio','fiscal_autonomy':'Fiscal autonomy','pop80_share':'Aged 80 years or older'}
m=C[C.id=='M01_main'].set_index('variable');rows=['z_'+k for k in NM];m=m.loc[rows]
NB=['M01_main','A_crudeE','A_drop2019','A_drop2020','A_drop2021','A_drop2022','A_drop2023','A_drop2024','A_2019_2021','A_2022_2024','A_drop2020_2021','A_dropJeju','A_dropSejong','A_dropGunwi','A_dropVillageInterp','K_nospatial','K_typeI','K_typeII','K_typeIII','K_typeIV']
LAB={'M01_main':'Main model','A_crudeE':'Crude expected counts','A_drop2019':'Without 2019','A_drop2020':'Without 2020','A_drop2021':'Without 2021','A_drop2022':'Without 2022','A_drop2023':'Without 2023','A_drop2024':'Without 2024','A_2019_2021':'2019–2021 only','A_2022_2024':'2022–2024 only','A_drop2020_2021':'Without 2020–2021','A_dropJeju':'Without Jeju cities','A_dropSejong':'Without Sejong','A_dropGunwi':'Without Gunwi','A_dropVillageInterp':'Without interpolated village values','K_nospatial':'No spatial effect','K_typeI':'Type I interaction','K_typeII':'Type II interaction','K_typeIII':'Type III interaction','K_typeIV':'Type IV interaction'}
e=C[(C.variable=='z_university_graduate_share')&C.id.isin(NB)].set_index('id').loc[NB]
f,ax=plt.subplots(1,2,figsize=(10,6.2),gridspec_kw={'width_ratios':[1,1]})
for a,d,labs,letter in((ax[0],m,[NM[v[2:]] for v in rows],'A'),(ax[1],e,[LAB[i] for i in NB],'B')):
    y=np.arange(len(d))[::-1];cr=d.credible.astype(bool).values
    a.errorbar(d.irr,y,xerr=[d.irr-d.irr_lo,d.irr_hi-d.irr],fmt='none',ecolor='#444',elinewidth=1,capsize=2)
    a.scatter(d.irr,y,s=28,c=np.where(cr,'#c0392b','#7f8c8d'),zorder=3,marker='s')
    a.axvline(1,color='k',lw=.8,ls='--');a.set_yticks(y);a.set_yticklabels(labs);a.set_xlabel('Incidence rate ratio per 1 SD (95% CrI)')
    a.text(-0.02,1.03,letter,transform=a.transAxes,fontsize=22,fontweight='bold',ha='right')
ax[0].axhline(len(m)-9-.5,color='#999',lw=.6)
from matplotlib.lines import Line2D
ax[1].legend(handles=[Line2D([],[],marker='s',ls='',color='#c0392b',label='95% CrI excludes 1'),Line2D([],[],marker='s',ls='',color='#7f8c8d',label='95% CrI includes 1')],loc='upper center',bbox_to_anchor=(0.5,-0.09),ncol=2,fontsize=8,frameon=False)
plt.tight_layout();[f.savefig(f'{O}/Figure2.{x}',bbox_inches='tight',dpi=600 if x=='tif' else 300,**({'pil_kwargs':{'compression':'tiff_lzw'}} if x=='tif' else {})) for x in('png','tif','pdf')]
print('ratio range',round(lo,3),round(hi,3));print(e[['irr','irr_lo','irr_hi','credible']].round(4).to_string())
