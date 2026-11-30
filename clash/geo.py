import pickle,numpy as np,re,collections
from shapely.geometry import Polygon,Point
o=pickle.load(open('dxf/extract.pkl','rb')); ab=o['ABS']
g=collections.defaultdict(list)
for d in ab:
    if d['t']=='MTEXT':
        a,b=d['txt'].split('+'); g[int(a)*1000+int(b)].append(np.array(d['p']))
S=np.array(sorted(g),float); A=np.array([max(g[s],key=lambda p:p[0]) for s in S])
# extension north beyond last label using EJE chain
ch=[]
for d in ab:
    if d['t']=='LWPOLYLINE' and 'EJE' in d['l']:
        p=np.array(d['pts'])
        if p[:,1].min()>107500 and p[:,0].min()<101870 and p[:,0].min()>101825: ch.append(p)
pts=np.vstack(ch); pts=pts[np.argsort(pts[:,1])]
_,u=np.unique(pts.round(2),axis=0,return_index=True); pts=pts[np.sort(u)]
pts=pts[np.argsort(pts[:,1])]
pts=pts-pts[0]+A[-1]
ext=np.hypot(*np.diff(np.vstack([A[-1],pts[1:]]),axis=0).T).cumsum()+S[-1]
A=np.vstack([A,pts[1:]]); S=np.r_[S,ext]
def station(P):
    P=np.atleast_2d(P); a=A[:-1]; v=np.diff(A,axis=0); vv=(v*v).sum(1)
    out=np.zeros((len(P),3))
    for k,p in enumerate(P):
        t=np.clip(((p-a)*v).sum(1)/vv,0,1); q=a+t[:,None]*v; dd=np.hypot(*(p-q).T); i=dd.argmin()
        cr=v[i,0]*(p-a[i])[1]-v[i,1]*(p-a[i])[0]
        out[k]=(S[i]+t[i]*(S[i+1]-S[i]), dd[i], np.sign(cr))
    return out
# UE polygons ordered S->N
pls=[d for d in o['UE'] if d['t']=='LWPOLYLINE' and d['l']=='0']
polys=[Polygon(d['pts']) for d in pls]
cent=np.array([[p.centroid.x,p.centroid.y] for p in polys]); stc=station(cent)[:,0]
order=np.argsort(stc)
