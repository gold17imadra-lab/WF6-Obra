import ezdxf,collections,pickle,sys
from ezdxf import path as P
d=ezdxf.readfile('/mnt/user-data/uploads/FINAL_V004.dxf')
m=d.modelspace()
geo=collections.defaultdict(list); err=collections.Counter(); cnt=collections.Counter()
SKIP={'TEXT','MTEXT','HATCH','WIPEOUT','SOLID','LEADER','POINT','DIMENSION','ATTRIB','MULTILEADER','IMAGE','3DSOLID','REGION','BODY'}
def walk(ents,depth,blk,player):
    for v in ents:
        t=v.dxftype(); L=v.dxf.layer.split('$0$')[-1]
        if L=='0' and player: L=player
        if t=='INSERT':
            if depth<7:
                try: walk(v.virtual_entities(),depth+1,blk or v.dxf.name,L)
                except Exception as e: err[(blk or v.dxf.name,'insert:'+type(e).__name__)]+=1
            continue
        cnt[blk or '-']+=1
        if t in SKIP: continue
        try:
            pts=[(round(p.x,2),round(p.y,2)) for p in P.make_path(v).flattening(0.08)]
            if len(pts)>1: geo[(blk or '-',L)].append(pts)
        except Exception as e: err[(blk,t)]+=1
walk(m,0,None,None)
print(cnt); print(err.most_common(20))
pickle.dump(dict(geo),open('fed2.pkl','wb'))
ks=collections.defaultdict(list)
for (b,l),v in geo.items(): ks[b].append((l,len(v)))
for b in ks: print(b, sorted(ks[b],key=lambda x:-x[1])[:25])
