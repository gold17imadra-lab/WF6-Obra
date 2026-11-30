import pandas as pd,numpy as np,matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
p=pd.read_pickle('puntos.pkl'); d=pd.read_pickle('clashes_v02_ue.pkl'); pil=pd.read_csv('pilas_estacion.csv',index_col=0).iloc[:,0]
ue=pd.read_csv('UE_BRT_MIXTOS_WF6.csv').set_index('UE_MIXTOS'); t=pd.read_pickle('termo_cruce.pkl')
s=d[d.test.str.startswith(('16','17'))]; b=(s.abscisa_m//25).astype(int); surf=s.groupby(b).z.quantile(0.75).rolling(5,center=True,min_periods=1).median()
def cat(r):
    g={'Alcantarillado':'H','Acueducto':'H'}
    if r.red1 in('Pavimento','Urbanismo / espacio público') or r.red2 in('Pavimento','Urbanismo / espacio público'): return 'Red vs pavimento / espacio público'
    if r.red1=='Gas natural' or r.red2=='Gas natural': return 'Con red de gas (Vanti)'
    h=(r.red1 in g)+(r.red2 in g)
    return {2:'Húmeda vs húmeda (EAAB)',1:'Húmeda vs seca',0:'Seca vs seca (Enel/TEL)'}[h]
p['categoria_cruce']=p.apply(cat,axis=1); p.to_pickle('puntos.pkl')
COL={'Húmeda vs húmeda (EAAB)':'#1f5fbf','Húmeda vs seca':'#7b3fbf','Seca vs seca (Enel/TEL)':'#e08a00','Con red de gas (Vanti)':'#d62728','Red vs pavimento / espacio público':'#6b6b6b'}
SZ={'Alta':38,'Media':20,'Baja':10}
for u,r in ue.iterrows():
    q=p[p.UE==u]; a0,a1=r.Abs_inicio_m,min(r.Abs_fin_m,q.abscisa_m.max()+10) if len(q) else r.Abs_fin_m
    a1=max(a1,r.Abs_fin_m)
    fig,ax=plt.subplots(figsize=(15,5.2),dpi=150)
    xs=np.arange(a0-10,a1+10,5); ax.plot(xs,np.interp(xs,surf.index*25+12.5,surf.values),color='#5a8f29',lw=2,label='Superficie aprox. (modelo vías/EP)')
    for c,col in COL.items():
        k=q[q.categoria_cruce==c]
        ax.scatter(k.abscisa_m,k.z,s=k.sev.map(SZ),c=col,alpha=.75,edgecolors='white',linewidths=.4,label=f'{c} ({len(k)})')
    for pn,ps in pil.items():
        if a0-5<=ps<=a1+5:
            ax.axvline(ps,color='#999',lw=.5,ls=':'); ax.text(ps,1.01,pn,transform=ax.get_xaxis_transform(),rotation=90,fontsize=6,ha='center',va='bottom',color='#555')
    tt=t[t.UE==u]
    for _,rr in tt.iterrows():
        if rr.st_ini==rr.st_ini: ax.axvspan(rr.w_ini,rr.w_fin,color='#ffd54f',alpha=.12,lw=0)
    ax.set_xlim(a0-10,a1+10)
    ticks=np.arange(np.ceil((a0)/25)*25,a1+1,50); ax.set_xticks(ticks); ax.set_xticklabels([f'K{int(v//1000)}+{int(v%1000):03d}' for v in ticks],fontsize=7,rotation=45)
    ax.set_ylabel('Cota (m.s.n.m.)'); ax.grid(alpha=.25)
    ax.set_title(f'Perfil longitudinal de interferencias – UE {r.UE_BRT}/{u} ({r.Descripcion}) – {len(q)} puntos reales',fontsize=10,pad=28)
    ax.legend(fontsize=7,loc='upper left',bbox_to_anchor=(1.005,1),frameon=False,title='Tamaño = severidad\nFranja amarilla = tramo reportado\npor Termotécnica (sep-2026)',title_fontsize=7)
    fig.tight_layout(); fig.savefig(f'out/perfiles/Perfil_UE{u}.png'); plt.close(fig)
print('ok')
