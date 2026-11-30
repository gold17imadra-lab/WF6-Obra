import numpy as np,pandas as pd,uuid
exec(open('geo.py').read())
p=pd.read_pickle('puntos.pkl')
FT=3.28084
ZON=['AP-0350','AP-0343','AP-0367','AP-0311','AP-0180','AP-0181','AP-0171','AP-0163','AP-0044','AP-0083','AP-0076','AP-0051']
def tangent(s):
    i=int(np.clip(np.searchsorted(S,s),1,len(S)-1)); v=A[i]-A[i-1]; return v/np.linalg.norm(v)
def axisP(s): return np.array([np.interp(s,S,A[:,0]),np.interp(s,S,A[:,1])])
def quat(m):
    t=np.trace(m)
    if t>0:
        s=np.sqrt(t+1)*2; w=.25*s; x=(m[2,1]-m[1,2])/s; y=(m[0,2]-m[2,0])/s; z=(m[1,0]-m[0,1])/s
    else:
        i=np.argmax(np.diag(m))
        if i==0: s=np.sqrt(1+m[0,0]-m[1,1]-m[2,2])*2; w=(m[2,1]-m[1,2])/s; x=.25*s; y=(m[0,1]+m[1,0])/s; z=(m[0,2]+m[2,0])/s
        elif i==1: s=np.sqrt(1+m[1,1]-m[0,0]-m[2,2])*2; w=(m[0,2]-m[2,0])/s; x=(m[0,1]+m[1,0])/s; y=.25*s; z=(m[1,2]+m[2,1])/s
        else: s=np.sqrt(1+m[2,2]-m[0,0]-m[1,1])*2; w=(m[1,0]-m[0,1])/s; x=(m[0,2]+m[2,0])/s; y=(m[1,2]+m[2,1])/s; z=.25*s
    return x,y,z,w
def K(m): m=round(m); return f'K{m//1000}+{m%1000:03d}'
def slab(nv,c,half):  # conserva c-half <= n·x <= c+half
    nv=np.asarray(nv,float); return [(nv,c-half),(-nv,-(c+half))]
def view(name,eye,d,height,planes):
    d=d/np.linalg.norm(d); r=np.cross(d,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,d)
    a,b,c,w=quat(np.column_stack([r,u,-d])); e=eye*FT
    cps=''.join(f'''
            <clipplane state="enabled" distance="0.0000000000" alignment="custom">
              <plane distance="{dd*FT:.6f}">
                <vec3f x="{n[0]:.10f}" y="{n[1]:.10f}" z="{n[2]:.10f}"/>
              </plane>
            </clipplane>''' for n,dd in planes)
    return f'''      <view name="{name}" guid="{uuid.uuid4()}">
        <viewpoint render="shaded">
          <camera projection="ortho" near="0.1000000000" far="2000.0000000000" aspect="1.7777777778" height="{height*FT:.6f}">
            <position><pos3f x="{e[0]:.6f}" y="{e[1]:.6f}" z="{e[2]:.6f}"/></position>
            <rotation><quaternion a="{a:.10f}" b="{b:.10f}" c="{c:.10f}" d="{w:.10f}"/></rotation>
          </camera>
          <up><vec3f x="0.0000000000" y="0.0000000000" z="1.0000000000"/></up>
        </viewpoint>
        <clipplaneset linked="0" current="0" mode="planes" enabled="1">
          <range><box3f><min><pos3f x="1.0000000000" y="1.0000000000" z="1.0000000000"/></min><max><pos3f x="0.0000000000" y="0.0000000000" z="0.0000000000"/></max></box3f></range>
          <clipplanes>{cps}
          </clipplanes>
          <box><box3f><min><pos3f x="1.0000000000" y="1.0000000000" z="1.0000000000"/></min><max><pos3f x="0.0000000000" y="0.0000000000" z="0.0000000000"/></max></box3f></box>
          <box-rotation><rotation><quaternion a="0.0000000000" b="0.0000000000" c="0.0000000000" d="1.0000000000"/></rotation></box-rotation>
        </clipplaneset>
      </view>'''
T,L,rows=[],[],[]
for i,zid in enumerate(ZON,1):
    q=p[p.zona_apique==zid]; C=np.array([q.x.mean(),q.y.mean()]); z0=float(q.z.median()); s=float(q.abscisa_m.mean())
    t=tangent(s); n=np.array([-t[1],t[0]]); ap=axisP(s); oz=float(n@(C-ap)); ue=int(q.UE.mode().iloc[0]) if zid!='AP-0311' else 235; cos='Occ' if oz>0 else 'Ori'
    t3=np.r_[t,0]; n3=np.r_[n,0]; zc=z0-1.5
    zpl=[(np.array([0,0,1.]),z0-7),(np.array([0,0,-1.]),-(z0+4))]
    # transversal: corte de 1,2 m perpendicular al eje, ancho 50 m centrado en la zona, mirando en sentido de abscisas crecientes
    cen=np.r_[C,zc]
    pl=slab(t3,t3[:2]@C,0.6)+slab(n3,n3[:2]@C,25)+zpl
    T.append(view(f'T{i:02d} {zid} | UE {ue} | {K(s)} {cos} | transversal',cen-t3*80,t3,28,pl))
    # longitudinal: franja de 8 m en el costado de la zona, 70 m a lo largo, mirada desde el oriente (abscisas crecen a la derecha)
    pl=slab(t3,t3[:2]@C,35)+slab(n3,n3[:2]@C,4)+zpl
    L.append(view(f'L{i:02d} {zid} | UE {ue} | {K(s-35)}-{K(s+35)} {cos} | longitudinal',cen-n3*80,n3,40,pl))
    rows.append([f'T{i:02d} / L{i:02d}',zid,ue,K(s),cos,round(z0,2),len(q)])
hdr='<?xml version="1.0" encoding="UTF-8" ?>\n\n<exchange xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://download.autodesk.com/us/navisworks/schemas/nw-exchange-12.0.xsd" units="ft" filename="" filepath="">\n  <viewpoints>\n'
out=hdr+f'    <viewfolder name="WF6_CORTES_OFICIO_1130" guid="{uuid.uuid4()}">\n'
out+=f'    <viewfolder name="1 Transversales" guid="{uuid.uuid4()}">\n'+'\n'.join(T)+'\n    </viewfolder>\n'
out+=f'    <viewfolder name="2 Longitudinales" guid="{uuid.uuid4()}">\n'+'\n'.join(L)+'\n    </viewfolder>\n'
out+='    </viewfolder>\n  </viewpoints>\n</exchange>\n'
open('/mnt/user-data/outputs/WF6_Cortes_Oficio_1130.xml','w',encoding='utf-8').write(out)
import xml.dom.minidom; xml.dom.minidom.parseString(out.encode()); print('xml ok')
for r in rows: print(r)
