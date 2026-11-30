import pandas as pd,numpy as np
d=pd.read_pickle('clashes.pkl'); ue=pd.read_csv('UE_BRT_MIXTOS_WF6.csv')
X=d[['x','y']].values; c=X.mean(0); _,_,vt=np.linalg.svd(X-c,full_matrices=False); ax=vt[0]
if ax[1]<0: ax=-ax
t=(X-c)@ax; bins=np.arange(t.min(),t.max()+100,100); idx=np.digitize(t,bins)
P=np.array([X[idx==i].mean(0) for i in np.unique(idx)])
# suavizado
from scipy.ndimage import uniform_filter1d
P=np.c_[uniform_filter1d(P[:,0],3,mode='nearest'),uniform_filter1d(P[:,1],3,mode='nearest')]
seg=np.diff(P,axis=0); L=np.r_[0,np.cumsum(np.hypot(*seg.T))]
def proj(p):
    best=(1e18,0,0)
    for i in range(len(seg)):
        a=P[i]; v=seg[i]; tt=np.clip(((p-a)@v)/(v@v),0,1); q=a+tt*v; dd=np.hypot(*(p-q))
        if dd<best[0]: best=(dd,L[i]+tt*np.hypot(*v),np.sign(v[0]*(p-a)[1]-v[1]*(p-a)[0]))
    return best
r=np.array([proj(p) for p in X])
scale=(23016-18960)/L[-1]
d['abscisa_m']=18960+r[:,1]*scale
d['offset_m']=r[:,0]*r[:,2]
d['costado']=np.where(d.offset_m>0,'Occidental','Oriental')
def k(m): return f"K{int(m//1000)}+{int(m%1000):03d}"
d['abscisa']=d.abscisa_m.map(k)
def find(m):
    s=ue[(ue.Abs_inicio_m<=m)&(m<ue.Abs_fin_m)]
    if len(s)==0: s=ue.iloc[[0]] if m>=23016 else ue.iloc[[-1]]
    return s.iloc[0]
u=d.abscisa_m.map(find)
d['UE_BRT']=[x.UE_BRT for x in u]; d['UE']=[x.UE_MIXTOS for x in u]; d['tramo']=[x.Descripcion for x in u]; d['UE_oficio']=[x.En_oficio_CCT for x in u]
d.to_pickle('clashes_ue.pkl'); np.save('centerline.npy',P)
print(scale); print(d.groupby('UE').size()); print(d.costado.value_counts())
