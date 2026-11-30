import json,numpy as np,pandas as pd
exec(open('geo.py').read())
D=json.load(open('/home/claude/dash/site/data/wf6.json'))
OX,OY=D['geo']['origin']
def so(pts):
    P=np.array(pts)+[OX,OY]; r=station(P); return [[round(a,1),round(b*c,1)] for a,b,c in r]
g=D['geo']
g['ue_so']=[{'ue':u['ue'],'pts':so(u['pts'])} for u in g['ue']]
g['lim_so']=so(g['limite'])
g['pilas_so']=[[n,st,round(float(station(np.array([x+OX,y+OY]))[0][1]*station(np.array([x+OX,y+OY]))[0][2]),1)] for n,x,y,st in g['pilas']]
# offset de puntos
p=pd.read_pickle('puntos.pkl').set_index('punto')
ci=D['cols'].index('id')
D['cols'].append('off')
for r in D['pts']: r.append(round(float(p.loc[r[ci],'offset_m']),1))
for k in ['ue','limite','eje','pilas']: g.pop(k,None)
offs=[r[-1] for r in D['pts']]; print('offset range',np.percentile(offs,[1,50,99]),min(offs),max(offs))
print('lim off range',min(q[1] for q in g['lim_so']),max(q[1] for q in g['lim_so']))
import math
def clean(o):
    if isinstance(o,float) and math.isnan(o): return None
    if isinstance(o,list): return [clean(x) for x in o]
    if isinstance(o,dict): return {k:clean(v) for k,v in o.items()}
    return o
json.dump(clean(D),open('/home/claude/dash/site/data/wf6.json','w'),ensure_ascii=False,separators=(',',':'),allow_nan=False)
print(sum(len(u['pts']) for u in g['ue_so']),len(g['lim_so']))
