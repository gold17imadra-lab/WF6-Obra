import pandas as pd,numpy as np,json,pickle,re,os
from PIL import Image
exec(open('geo.py').read())   # A,S (eje), station(), polys, order
p=pd.read_pickle('puntos.pkl'); ue=pd.read_csv('UE_BRT_MIXTOS_WF6.csv').set_index('UE_MIXTOS')
ue['Descripcion']=ue.Descripcion.str.replace('Heroes','Héroes').str.replace(' - ',' – ')
d=pd.read_pickle('clashes_v02_ue.pkl')
OX,OY=101000.0,103800.0
ESP={'Alcantarillado':'Redes húmedas','Acueducto':'Redes húmedas','Energía':'Redes secas','Telecomunicaciones':'Redes secas','Gas natural':'Redes secas','Alumbrado público':'Redes secas','Pavimento':'Pavimentos','Urbanismo / espacio público':'Urbanismo'}
p=p.sort_values(['UE','abscisa_m']).reset_index(drop=True)
# ---- atlas de imágenes por UE (tiles 256, 10x10)
T=256; N=10; atl={}; files=[]
for u,g in p.groupby('UE'):
    ids=list(g.punto)
    for k in range(0,len(ids),N*N):
        chunk=ids[k:k+N*N]; nm=f'ue{u}_{k//(N*N)}.jpg'
        rows=(len(chunk)+N-1)//N
        im=Image.new('RGB',(T*N,T*rows),'white')
        for i,pid in enumerate(chunk):
            t=Image.open(f'/home/claude/img/UE_{u}/{pid}.jpg').convert('RGB').resize((T,T),Image.LANCZOS)
            im.paste(t,((i%N)*T,(i//N)*T)); atl[pid]=(nm,i)
        if not os.path.exists(f'/home/claude/dash/site/img/{nm}'): im.save(f'/home/claude/dash/site/img/{nm}',quality=74,optimize=True,progressive=True); files.append(nm)
print('atlases',len(files))
EST_S={'Proyectada':'PRY','Existente – mantener':'EXM','Existente – intervenir':'EXI','Existente – sin acción definida':'EXS','Sin estado en modelo':'SE','Superficie (vías/EP)':'SUP'}
ORIG={'Diseño vs diseño':'DD','Diseño vs existente: red proyectada':'PE','Diseño vs existente: red intervenida':'IE','Condición existente':'CE','Red existente que permanece':'SB','Diseño: red proyectada':'SB','Diseño: red existente intervenida':'SB','No concluyente':'NC'}
def oc(o): return next(v for k,v in ORIG.items() if o.startswith(k))
def r2(v,n=2): return None if v!=v else round(float(v),n)
pts=[]
for _,r in p.iterrows():
    e1=ESP[r.red1]; e2=ESP[r.red2]
    pts.append([r.punto,int(r.UE),round(r.abscisa_m,1),('O' if r.costado=='Occidental' else 'R'),r.entre_calles or '',r.calle_cercana or '',r.pila_ref if r.pila_ref==r.pila_ref else '',
      round(r.x-OX,2),round(r.y-OY,2),round(r.z,2),r2(r.prof_aprox_m) if 0<r.prof_aprox_m<8 else None,
      e1,r.red1,r.empresa1,EST_S[r.estado1],(r.elemento1 if r.elemento1==r.elemento1 else ''),r2(r.diam1,3),(r.mat1 if r.mat1==r.mat1 else ''),
      e2,r.red2,r.empresa2,EST_S[r.estado2],(r.elemento2 if r.elemento2==r.elemento2 else ''),r2(r.diam2,3),(r.mat2 if r.mat2==r.mat2 else ''),
      r.clasificacion.replace('Real: ',''),oc(r.origen),r.sev,r2(r.dist_min,3),r.zona_apique,r.alternativa_preliminar,r.responsable_sugerido,
      r.test,r.choque_rep,atl[r.punto][0],atl[r.punto][1],int(r.n_choques),(r.interf1 or r.interf2 or '')])
cols=['id','ue','st','cos','entre','calle','pila','x','y','z','prof','esp1','red1','emp1','est1','el1','d1','m1','esp2','red2','emp2','est2','el2','d2','m2','clas','ori','sev','dist','zona','alt','resp','test','choque','atlas','idx','nch','at13']
# ---- geometría
geo={}
geo['ue']=[]
UEMAP={0:243,1:242,2:241,3:240,4:239,5:238,6:237,7:236,8:235,10:234,9:234,11:233}
for i,P in enumerate(polys):
    Q=P.simplify(0.8); xy=np.array(Q.exterior.coords)-[OX,OY]
    geo['ue'].append({'ue':UEMAP[i],'pts':np.round(xy,1).tolist()})
lim=[dd for dd in o['UE'] if dd['t']=='LWPOLYLINE' and 'LIMITE' in dd['l']][0]
from shapely.geometry import LineString
lm=np.array(LineString(lim['pts']).simplify(1.0).coords)-[OX,OY]; geo['limite']=np.round(lm,1).tolist()
geo['eje']=np.round(A-[OX,OY],1).tolist(); geo['eje_st']=np.round(S,1).tolist()
pil=pickle.load(open('dxf/pilas.pkl','rb')); pst=pd.read_csv('pilas_estacion.csv',index_col=0).iloc[:,0]
PP={a['00_ELE_ID'].strip():p_ for n,p_,a in pil if '00_ELE_ID' in a}
geo['pilas']=[[k,round(PP[k][0]-OX,1),round(PP[k][1]-OY,1),round(float(v),1)] for k,v in pst.items() if 18940<=v<=23100]
cal=pd.read_csv('calles_estacion.csv',index_col=0).iloc[:,0]
# posición de etiqueta de calle sobre el eje
def at_st(s):
    i=np.searchsorted(S,s); i=min(max(i,1),len(S)-1); t=(s-S[i-1])/(S[i]-S[i-1]); return A[i-1]+t*(A[i]-A[i-1])
geo['calles']=[[k,round(float(v),1)]+np.round(at_st(v)-[OX,OY],1).tolist() for k,v in cal.items() if 18950<=v<=23050]
geo['origin']=[OX,OY]
# superficie
s_=d[d.test.str.startswith(('16','17'))]; b=(s_.abscisa_m//25).astype(int); surf=s_.groupby(b).z.quantile(0.75).rolling(5,center=True,min_periods=1).median()
geo['surf']=[[round(i*25+12.5,1),round(v,2)] for i,v in surf.items() if 18900<i*25<23100]
geo['ues']=[{'ue':int(u),'brt':int(x.UE_BRT),'ini':float(x.Abs_inicio_m),'fin':float(x.Abs_fin_m),'desc':x.Descripcion,'oficio':bool(x.En_oficio_CCT=='Sí' or u in(235,240,242))} for u,x in ue.iterrows()]
# zonas apique
z=p[p.zona_apique!=''].groupby('zona_apique').agg(ue=('UE','first'),st=('abscisa_m','median'),cos=('costado','first'),entre=('entre_calles','first'),pila=('pila_ref','first'),
  n=('punto','size'),alta=('sev',lambda s:int((s=='Alta').sum())),ids=('punto',list),x=('x','mean'),y=('y','mean'),
  prof=('prof_aprox_m',lambda s:round(float(s[(s>0)&(s<8)].median()),2) if ((s>0)&(s<8)).any() else None))
emp=p[p.zona_apique!=''].groupby('zona_apique').apply(lambda g:sorted((set(g.empresa1)|set(g.empresa2))-{'Termotécnica (vías)','Termotécnica (EP)'}))
zon=[[k,int(r.ue),round(r.st,1),('O' if r.cos=='Occidental' else 'R'),r.entre or '',r.pila if r.pila==r.pila else '',int(r.n),int(r.alta),round(r.x-OX,1),round(r.y-OY,1),r.prof,emp[k],r.ids] for k,r in z.iterrows()]
data={'cols':cols,'pts':pts,'geo':geo,'zonas':zon,'atlas':{'tile':T,'n':N},'meta':{'corte':'2026-11-26','modelo':'WF6_FED_COORD_V01 (NWD ML1 V52 + 12 NWC ACC) · Clash Detective 25-nov-2026','choques_reales':int(d.clasificacion.str.startswith('Real').sum()),'choques_total':int(len(d))}}
json.dump(data,open('/home/claude/dash/site/data/wf6.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(pts),len(zon),os.path.getsize('/home/claude/dash/site/data/wf6.json')/1e6,'MB')
