import ezdxf,collections,pickle
from ezdxf import path as P
d=ezdxf.readfile('/mnt/user-data/uploads/FINAL_V004.dxf')
m=d.modelspace()
top=collections.Counter((e.dxftype(),e.dxf.layer,(e.dxf.name if e.dxftype()=='INSERT' else '')) for e in m)
for k,v in top.most_common(40): print('TOP',v,k)
c=collections.Counter(); geo=collections.defaultdict(list); txt=[]
def walk(ents,depth,path):
    for v in ents:
        t=v.dxftype(); L=v.dxf.layer
        if t=='INSERT':
            if depth<6:
                try: walk(v.virtual_entities(),depth+1,path+[v.dxf.name])
                except Exception as e: pass
            continue
        key=(path[0] if path else '-',L.split('$0$')[-1],t); c[key]+=1
        if t in('LWPOLYLINE','LINE','ARC','POLYLINE','CIRCLE','SPLINE','ELLIPSE','3DFACE','MESH','POLYFACE'):
            try:
                pts=[(round(p.x,2),round(p.y,2),round(p.z,2)) for p in P.make_path(v).flattening(0.05)]
                if len(pts)>1: geo[key[:2]].append(pts)
            except Exception: pass
        elif t in('TEXT','MTEXT'):
            try:
                s=v.plain_text() if t=='MTEXT' else v.dxf.text; ins=v.dxf.insert
                txt.append((key[:2],s,ins.x,ins.y))
            except: pass
walk(m,0,[])
for k,v in c.most_common(120): print(v,k)
pickle.dump((dict(geo),txt),open('fed_raw.pkl','wb'))
