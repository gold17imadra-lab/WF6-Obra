import pandas as pd,numpy as np,re
exec(open('geo.py').read())
from shapely.strtree import STRtree
d=pd.read_pickle('clashes_v02.pkl')
UEMAP={0:243,1:242,2:241,3:240,4:239,5:238,6:237,7:236,8:235,10:234,9:234,11:233}
ue=pd.read_csv('UE_BRT_MIXTOS_WF6.csv'); print(ue.columns.tolist())
X=d[['x','y']].values
r=station(X); d['abscisa_m']=r[:,0]; d['offset_m']=r[:,1]*r[:,2]
d['costado']=np.where(d.offset_m>0,'Occidental','Oriental')   # eje S->N: izquierda = occidente
d['abscisa']=d.abscisa_m.map(lambda m:f"K{int(m//1000)}+{int(round(m%1000)):03d}" if round(m%1000)<1000 else f"K{int(m//1000)+1}+000")
uev=[];dist=[]
for p in X:
    P=Point(p); ds=[pl.distance(P) for pl in polys]; i=int(np.argmin(ds)); uev.append(UEMAP[i]); dist.append(ds[i])
d['UE']=uev; d['dist_poligono_UE_m']=np.round(dist,1)
d['ubicacion_UE']=np.where(d.dist_poligono_UE_m==0,'Dentro del polígono UE',np.where(d.dist_poligono_UE_m<=20,'Borde (≤20 m)','Fuera del polígono (>20 m)'))
u=ue.set_index('UE_MIXTOS')
d['UE_BRT']=d.UE.map(u.UE_BRT); d['tramo']=d.UE.map(u.Descripcion); d['UE_oficio']=d.UE.map(u.En_oficio_CCT)
d['UE_txt']=d.UE_BRT.astype(str)+'/'+d.UE.astype(str)
# calles: estación de cada etiqueta de calle sobre el corredor
nom=[(t,p) for t,p,b in o['NOM']]
rows=[]
for t,p in nom:
    T=t.upper().replace('AV.','AVENIDA').strip()
    m=re.search(r'CALLE\s+(\d+[A-Z]?)(?!\s*S)',T)
    if not m or 'SUR' in T or 'CARRERA' in T and 'CALLE' not in T: continue
    s,o_,_=station(np.array(p))[0]
    if o_<150 and 18900<s<23100: rows.append((f'Calle {m.group(1)}',s))
cal=pd.DataFrame(rows,columns=['calle','st']).groupby('calle').st.median().sort_values()
print(cal.round(0).to_string())
cs=cal.values; cn=cal.index.values
def entre(s):
    i=np.searchsorted(cs,s)
    a=cn[i-1] if i>0 else None; b=cn[i] if i<len(cn) else None
    near=cn[np.abs(cs-s).argmin()]
    return near,(f'{a} – {b}' if a and b else (a or b))
r=[entre(s) for s in d.abscisa_m]; d['calle_cercana']=[x[0] for x in r]; d['entre_calles']=[x[1] for x in r]
d.to_pickle('clashes_v02_ue.pkl'); cal.to_csv('calles_estacion.csv')
print(d.ubicacion_UE.value_counts()); print(pd.crosstab(d.UE,d.ubicacion_UE))
# check consistencia abscisa vs tabla
bad=d[(d.abscisa_m<d.UE.map(u.Abs_inicio_m)-15)|(d.abscisa_m>d.UE.map(u.Abs_fin_m)+15)]
print('abscisa fuera de rango UE (>15m):',len(bad)); print(bad.groupby('UE').abscisa_m.describe().round(0))
