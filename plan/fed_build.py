import pickle,json,numpy as np,re,os,collections
from shapely.geometry import LineString,MultiLineString
from shapely.ops import linemerge
from shapely.strtree import STRtree
pl=json.load(open('/home/claude/dash/site/data/planta.json'))
A0=np.array(pl['A0']);d=np.array(pl['d']);n=np.array(pl['n'])
ax=np.array([[r[1],r[2]] for r in pl['ax']])
from shapely.geometry import LineString as LS
zone=LS(ax).buffer(190)   # in uv
g=pickle.load(open('fed2.pkl','rb'))
GB={'ACUEDUCTO':'acu','ALCA':'alc','ENEL_2':'ene','GAS':'gas','ETB':'etb','MOVISTAR':'mov','TIGO':'tig','SEM_3':'sem','MOD_LOZAS':'los'}
SKIP=re.compile(r'TEXTO|VP_LIMITES|VIEWPORT|RS_REVISION|^INTERFERENCIAS$|ESCUDO|VENTANA|LONDIPEN|NPOZO|COTAS|C-ROAD',re.I)
def state(b,l):
    u=l.upper()
    if re.search(r"RETIR|A RETIRAR|_RT\b|REUBICAD|TRASLADO|_R$|CANALIZ_COD_R|MN_R\b|''_R|_RETIR",u): return 'r'
    if re.search(r"PROY|PROYECT|_PR\b|_P$|TC2|CARGO ML1",u): return 'p'
    if re.search(r"EXIST|EXIS\b|EXIS_|_EX\b|MN_E|ACUEDEXISTENTE",u): return 'e'
    if b in('ETB','MOVISTAR') and u.startswith('TC1'): return 'e'
    if b=='TIGO' and re.search(r"_COD$",u): return 'e'
    if b=='ALCA' and re.search(r"AUDIT|WEU_PLU|SUMIDERO|DOMICILIARIA|ESTRUCT",u): return 'p'
    if b=='ACUEDUCTO' and u.startswith('B_'): return 'p'
    if b=='SEM_3' and re.search(r"^SEMA|SEMAFOROS|SEMÁFORO|PEDESTAL",u): return 'e'
    if b=='MOD_LOZAS': return 'p'
    return 'o'
out=collections.defaultdict(lambda:collections.defaultdict(list)); rep=collections.defaultdict(collections.Counter)
for (b,l),pls in g.items():
    if b not in GB or SKIP.search(l): continue
    s=state(b,l); rep[GB[b]][(s,l)]+=len(pls)
    for p in pls:
        a=np.array(p)-A0; q=np.c_[a@d,a@n]
        q=q[np.r_[True,np.hypot(*np.diff(q,axis=0).T)>0.02]]
        if len(q)>1: out[GB[b]][s].append(LineString(q))
os.makedirs('/home/claude/dash/site/data/redes',exist_ok=True)
meta={}
for gk,st in out.items():
    res={};npts=0
    for s,ls in st.items():
        ml=linemerge(MultiLineString(ls)) if len(ls)>1 else ls[0]
        parts=[]
        for part in getattr(ml,'geoms',[ml]):
            if not zone.intersects(part): continue
            if not zone.contains(part): part=part.intersection(zone)
            for pp in getattr(part,'geoms',[part]):
                if pp.geom_type!='LineString' or pp.length<0.05: continue
                c=(np.array(pp.simplify(0.04).coords)*10).round().astype(int)
                c=np.vstack([c[0],np.diff(c,axis=0)])  # delta
                parts.append(c.ravel().tolist()); npts+=len(c)
        res[s]=parts
    f=f'/home/claude/dash/site/data/redes/{gk}.json'; json.dump(res,open(f,'w'),separators=(',',':'))
    meta[gk]={s:len(v) for s,v in res.items()}
    print(gk,npts,round(os.path.getsize(f)/1e6,2),'MB',meta[gk])
json.dump(meta,open('/home/claude/dash/site/data/redes/meta.json','w'))
for gk in rep:
    print('\n',gk); [print('  ',s,c,l) for (s,l),c in sorted(rep[gk].items())]
