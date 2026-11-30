import pandas as pd,numpy as np
d=pd.read_pickle('clashes_v02_ue.pkl'); t=pd.read_pickle('termo_registros.pkl').reset_index(drop=True)
R=d[d.clasificacion.str.startswith('Real')].copy()
sevrank={'Alta':3,'Media':2,'Baja':1}
# tabla de puntos
R['pen']=-R.dist
pts=R.sort_values('pen',ascending=False).groupby('punto').agg(
    UE=('UE','first'),UE_txt=('UE_txt','first'),test=('test','first'),guid_rep=('guid','first'),choque_rep=('name','first'),
    n_choques=('guid','size'),abscisa_m=('abscisa_m','median'),offset_m=('offset_m','median'),costado=('costado','first'),
    x=('x','first'),y=('y','first'),z=('z','first'),grid=('grid','first'),entre_calles=('entre_calles','first'),calle_cercana=('calle_cercana','first'),
    red1=('red1','first'),empresa1=('empresa1','first'),estado1=('estado1','first'),elemento1=('elemento1','first'),codigo1=('codigo1','first'),diam1=('diametro_m1','max'),mat1=('material1','first'),
    red2=('red2','first'),empresa2=('empresa2','first'),estado2=('estado2','first'),elemento2=('elemento2','first'),codigo2=('codigo2','first'),diam2=('diametro_m2','max'),mat2=('material2','first'),
    clasificacion=('clasificacion','first'),origen=('origen','first'),dist_min=('dist','min'),
    sev=('severidad',lambda s:max(s,key=lambda v:sevrank.get(v,0))),
    fase1=('fase1','first'),fase2=('fase2','first'),interf1=('interf_AT131','first'),interf2=('interf_AT132','first'),ubicacion_UE=('ubicacion_UE','first'))
pts['abscisa']=pts.abscisa_m.map(lambda m:f"K{int(m//1000)}+{int(round(m%1000))%1000:03d}")
pts['pila_ref']=pts.grid.str.extract(r'^([SE]\d{2}-\d+)')[0]
pts=pts.reset_index()
# cruce con registros Termotécnica (ventana por pilas ±15 m, misma UE o adyacente)
TOL=15
t['w_ini']=t.st_ini-TOL; t['w_fin']=t.st_fin+TOL
t.loc[t.st_ini==t.st_fin,'w_ini']-=10; t.loc[t.st_ini==t.st_fin,'w_fin']+=10
match=[]
for i,r in t.iterrows():
    m=pts[(pts.abscisa_m>=r.w_ini)&(pts.abscisa_m<=r.w_fin)]
    match.append(m.punto.tolist())
t['puntos_modelo']=match; t['n_puntos_modelo']=t.puntos_modelo.map(len)
t['n_alta_modelo']=[ (pts.set_index('punto').loc[m,'sev']=='Alta').sum() if m else 0 for m in match]
def redes(m):
    if not m: return ''
    s=pts.set_index('punto').loc[m]; e=pd.concat([s.empresa1,s.empresa2]).value_counts()
    return ', '.join(f'{k} ({v})' for k,v in e.items())
t['empresas_modelo']=[redes(m) for m in match]
t['verificacion_BIM']=np.where(t.n_puntos_modelo>0,'Confirmada en el modelo 3D','Sin choque en el modelo 3D (revisar modelado/2D)')
cubiertos=set(p for m in match for p in m)
pts['reportado_termo']=pts.punto.isin(cubiertos)
pts.to_pickle('puntos.pkl'); t.to_pickle('termo_cruce.pkl')
print(t.groupby('UE').agg(reg=('pila_txt','size'),confirmados=('n_puntos_modelo',lambda s:(s>0).sum())))
x=pts.groupby('UE').agg(puntos=('punto','size'),alta=('sev',lambda s:(s=='Alta').sum()),
   en_termo=('reportado_termo','sum'),alta_no_rep=('reportado_termo',lambda s:((~s)&(pts.loc[s.index,'sev']=='Alta')).sum()))
print(x)
print(t[t.n_puntos_modelo==0][['UE','pila_txt','redes']].to_string()[:3000])
