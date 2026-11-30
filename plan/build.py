import sys; sys.path.insert(0,'/home/claude/clash')
import os; os.chdir('/home/claude/clash')
from geo import A,S,station,polys,order
from ue2 import UEMAP
import pickle,json,numpy as np,math,re
from shapely.geometry import LineString,Polygon,Point
from shapely.ops import unary_union
g,_=pickle.load(open('/home/claude/plan/geo_raw.pkl','rb')); T=pickle.load(open('/home/claude/plan/txt.pkl','rb'))
pil=pickle.load(open('dxf/pilas.pkl','rb'))
A0=A[0]; d=(A[-1]-A[0]); d=d/np.hypot(*d); n=np.array([-d[1],d[0]])
th=math.degrees(math.atan2(d[1],d[0]))
def uv(P): P=np.asarray(P,float)-A0; return np.c_[P@d,P@n]
ax=LineString(A); zone=ax.buffer(190)
def lay(names,tol,minlen=0,clip=zone):
    out=[]
    for L in names:
        for pl in g.get(L,[]):
            ls=LineString(pl) if len(pl)>1 else None
            if ls is None or ls.length<minlen: continue
            if not clip.intersects(ls): continue
            gg=ls.intersection(clip) if not clip.contains(ls) else ls
            for part in getattr(gg,'geoms',[gg]):
                if part.geom_type!='LineString' or part.length<minlen: continue
                c=np.array(part.simplify(tol).coords)
                q=(uv(c)*10).round().astype(int)
                out.append(q.ravel().tolist())
    return out
L={}
L['man']=lay(['EP_MANZANAS_E'],0.2)
L['lot']=lay(['EP_LOTES_E'],0.15,0.5,ax.buffer(120))
L['via']=lay(['EP_TIPO_DE_VIA_D','IV_BVIA_D'],0.1)
L['eje']=lay(['DG2_EJE DE VÍA'],0.1)
L['tren']=lay(['IP_EJES_TREN_D','IP_EJES_VIADUCTO_D'],0.1)
L['est']=lay(['IP_GEOMETRIA_D','IP_GEOMETRIA3_D','IP_PROYECCION_D'],0.05,0,ax.buffer(40))
L['pej']=lay(['IP_EJES_D'],0.05,0,ax.buffer(40))
L['lim']=lay(['EP_LIMITE INTERVENCION_100'],0.1,0,ax.buffer(400))
ues=[]
for k,i in enumerate(order):
    pass
for i,p in enumerate(polys):
    c=(uv(np.array(p.exterior.coords))*10).round().astype(int)
    ues.append({'ue':UEMAP[i],'p':c.ravel().tolist()})
# texts
tx=[]
seen=set()
for (Ly,s,x,y,rot,h) in T:
    if not zone.contains(Point(x,y)): continue
    if Ly in('EP_NOMENCLATURA_VIAL_D','EP_BASE_PATRIMONIO_TX'): k='calle'
    elif Ly=='F_TEXTO': k='hito'
    elif Ly.startswith('IT_TM_ABSCISADO'): k='abs'
    else: continue
    s=re.sub(r'\s+',' ',s).strip()
    if not s: continue
    u,v=uv([[x,y]])[0]; key=(k,s,round(u/30),round(v/30))
    if key in seen: continue
    seen.add(key)
    r=(rot-th)%360
    if 90<r<270: r-=180
    tx.append([k,s,round(u,1),round(v,1),round(r,1)])
pz=[]
for (_,(x,y),at) in pil:
    if zone.contains(Point(x,y)):
        u,v=uv([[x,y]])[0]; pz.append([at['00_ELE_ID'],round(u,1),round(v,1)])
# axis table station->u,v
st=np.arange(18900,23100,10.0); xy=np.c_[np.interp(st,S,A[:,0]),np.interp(st,S,A[:,1])]
axt=np.c_[st,uv(xy)].round(1).tolist()
# north direction in uv (screen): north=(0,1)
north=[round(float(np.array([0,1])@d),4),round(float(np.array([0,1])@n),4)]
out={'L':L,'ues':ues,'tx':tx,'pil':pz,'ax':axt,'north':north,'A0':A0.tolist(),'d':d.tolist(),'n':n.tolist()}
json.dump(out,open('/home/claude/dash/site/data/planta.json','w'),separators=(',',':'))
for k,v in L.items(): print(k,len(v),sum(len(x) for x in v)//2)
print(len(tx),len(pz),'theta',th, os.path.getsize('/home/claude/dash/site/data/planta.json')/1e6,'MB')
import collections;print(collections.Counter(t[0] for t in tx))
