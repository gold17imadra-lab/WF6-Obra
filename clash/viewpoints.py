import numpy as np,pandas as pd,uuid
exec(open('geo.py').read())
p=pd.read_pickle('puntos.pkl').sort_values(['UE','abscisa_m'])
ue=pd.read_csv('UE_BRT_MIXTOS_WF6.csv').set_index('UE_MIXTOS')
def tangent(s):
    i=int(np.clip(np.searchsorted(S,s),1,len(S)-1)); v=A[i]-A[i-1]; return v/np.linalg.norm(v)
def quat(R):
    m=R; t=np.trace(m)
    if t>0:
        s=np.sqrt(t+1)*2; w=.25*s; x=(m[2,1]-m[1,2])/s; y=(m[0,2]-m[2,0])/s; z=(m[1,0]-m[0,1])/s
    else:
        i=np.argmax(np.diag(m))
        if i==0: s=np.sqrt(1+m[0,0]-m[1,1]-m[2,2])*2; w=(m[2,1]-m[1,2])/s; x=.25*s; y=(m[0,1]+m[1,0])/s; z=(m[0,2]+m[2,0])/s
        elif i==1: s=np.sqrt(1+m[1,1]-m[0,0]-m[2,2])*2; w=(m[0,2]-m[2,0])/s; x=(m[0,1]+m[1,0])/s; y=.25*s; z=(m[1,2]+m[2,1])/s
        else: s=np.sqrt(1+m[2,2]-m[0,0]-m[1,1])*2; w=(m[1,0]-m[0,1])/s; x=(m[0,2]+m[2,0])/s; y=(m[1,2]+m[2,1])/s; z=.25*s
    return x,y,z,w
def cam(t,s):
    tg=np.r_[tangent(s),0]; perp=np.r_[-tg[1],tg[0],0]
    eye=t+(-tg*7+perp*5+np.r_[0,0,6])
    f=t-eye; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f)
    R=np.column_stack([r,u,-f]); return eye,quat(R)
def K(m): m=round(m); return f'K{m//1000}+{m%1000:03d}'
out=['<?xml version="1.0" encoding="UTF-8" ?>','','<exchange xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://download.autodesk.com/us/navisworks/schemas/nw-exchange-12.0.xsd" units="m" filename="" filepath="">','  <viewpoints>',f'    <viewfolder name="WF6_INTERFERENCIAS (dashboard)" guid="{uuid.uuid4()}">']
for u,g in p.groupby('UE',sort=False):
    out.append(f'      <viewfolder name="UE {ue.loc[u,"UE_BRT"]}-{u}" guid="{uuid.uuid4()}">')
    for _,r in g.iterrows():
        t=np.array([r.x,r.y,r.z]); e,(a,b,c,d)=cam(t,r.abscisa_m)
        nm=f'{r.punto} | {K(r.abscisa_m)} | {r.sev}'.replace('&','y')
        out.append(f'''        <view name="{nm}" guid="{uuid.uuid4()}">
          <viewpoint render="shaded">
            <camera projection="persp" near="0.1000000000" far="500.0000000000" aspect="1.3333333333" height="0.7853981634">
              <position><pos3f x="{e[0]:.4f}" y="{e[1]:.4f}" z="{e[2]:.4f}"/></position>
              <rotation><quaternion a="{a:.10f}" b="{b:.10f}" c="{c:.10f}" d="{d:.10f}"/></rotation>
            </camera>
            <up><vec3f x="0.0000000000" y="0.0000000000" z="1.0000000000"/></up>
          </viewpoint>
        </view>''')
    out.append('      </viewfolder>')
out+=['    </viewfolder>','  </viewpoints>','</exchange>','']
open('/mnt/user-data/outputs/WF6_Vistas_Interferencias.xml','w',encoding='utf-8').write('\n'.join(out))
print(len(p))
