import ezdxf,collections,pickle,sys
from ezdxf import path as P
d=ezdxf.readfile('/mnt/user-data/uploads/PLano_Base_1.dxf')
m=d.modelspace()
c=collections.Counter(); geo=collections.defaultdict(list); txt=[]
def walk(e,depth=0):
    for v in e.virtual_entities():
        t=v.dxftype(); L=v.dxf.layer.split('$0$')[-1]
        if t=='INSERT':
            if depth<6: walk(v,depth+1)
            continue
        c[(L,t)]+=1
        if t in('LWPOLYLINE','LINE','ARC','POLYLINE','CIRCLE','SPLINE','ELLIPSE'):
            try:
                pts=[(round(p.x,2),round(p.y,2)) for p in P.make_path(v).flattening(0.05)]
                if len(pts)>1: geo[L].append(pts)
            except Exception as ex: pass
        elif t in('TEXT','MTEXT'):
            try:
                s=v.plain_text() if t=='MTEXT' else v.dxf.text
                ins=v.dxf.insert; txt.append((L,s,ins.x,ins.y,v.dxf.get('rotation',0),v.dxf.get('char_height',v.dxf.get('height',1))))
            except: pass
for e in m: walk(e)
for k,v in sorted(c.items(),key=lambda x:-x[1])[:60]: print(v,k)
pickle.dump((dict(geo),txt),open('plan/geo_raw.pkl','wb'))
