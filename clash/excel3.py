import pandas as pd,numpy as np,os
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.utils import get_column_letter as L
from openpyxl.drawing.image import Image as XImg
from openpyxl.chart import BarChart,PieChart,Reference
from openpyxl.chart.series import DataPoint
from openpyxl.chart.label import DataLabelList
from openpyxl.worksheet.datavalidation import DataValidation
from PIL import Image as PImg
from openpyxl.drawing.spreadsheet_drawing import TwoCellAnchor,AnchorMarker
from openpyxl.utils.units import pixels_to_EMU as px
def place(ws,path,col,row,w,h,ox=4,oy=4):
    im=XImg(path); im.width=w; im.height=h
    a=TwoCellAnchor(editAs='oneCell'); a._from=AnchorMarker(col=col-1,colOff=px(ox),row=row-1,rowOff=px(oy)); a.to=AnchorMarker(col=col-1,colOff=px(ox+w),row=row-1,rowOff=px(oy+h))
    im.anchor=a; ws.add_image(im)
IMG='/home/claude/img'; LOGO='/home/claude/brand/image1.png'
p=pd.read_pickle('puntos.pkl'); ue=pd.read_csv('UE_BRT_MIXTOS_WF6.csv').set_index('UE_MIXTOS')
d=pd.read_pickle('clashes_v02_ue.pkl'); R=d[d.clasificacion.str.startswith('Real')]
p=p.sort_values(['UE','abscisa_m']).reset_index(drop=True); ue['Descripcion']=ue.Descripcion.str.replace('Heroes','Héroes'); p['tramo']=p.UE.map(ue.Descripcion)
# ---------- estilo de referencia ----------
FN='Artifakt Element Light'; NAVY='1F3864'; TOT='D9E1F2'; GRAYT='595959'
def fnt(sz=9,b=False,c=None,u=None): return Font(name=FN,size=sz,bold=b,color=c,underline=u)
def fill(c): return PatternFill('solid',fgColor=c)
sd=Side(style='thin',color='BFBFBF'); BR=Border(left=sd,right=sd,top=sd,bottom=sd)
CEN=Alignment(horizontal='center',vertical='center',wrap_text=True); LFT=Alignment(horizontal='left',vertical='center',wrap_text=True)
EST={'Proyectada':('Proyectada','E2EFDA','375623'),'Existente – mantener':('Existente – mantener','DDEBF7','1F3864'),'Existente – intervenir':('Existente – intervenir','FCE4D6','833C0B'),
     'Existente – sin acción definida':('Existente – sin acción','FFF2CC','7F6000'),'Sin estado en modelo':('Sin estado en modelo','F8CBAD','9C0006'),'Superficie (vías/EP)':('Pavimento / espacio público','EDEDED','404040')}
SEV={'Alta':('FFC7CE','9C0006'),'Media':('FFEB9C','9C5700'),'Baja':('C6EFCE','006100')}
CORTO={'Alcantarillado':'Alcantarillado','Acueducto':'Acueducto','Energía':'Energía','Telecomunicaciones':'Telecom.','Gas natural':'Gas','Alumbrado público':'Alumbrado','Pavimento':'Pavimento','Urbanismo / espacio público':'Espacio público'}
ORIG={'Diseño vs diseño':'Diseño vs diseño','Diseño vs existente: red proyectada':'Proyectada vs existente','Diseño vs existente: red intervenida':'Intervenida vs existente','Condición existente':'Condición existente','Red existente que permanece':'Existente bajo superficie','Diseño: red proyectada':'Proyectada bajo superficie','Diseño: red existente intervenida':'Intervenida bajo superficie','No concluyente':'No concluyente (sin estado)'}
def orig_c(o): return next(v for k,v in ORIG.items() if o.startswith(k))
p['origen_c']=p.origen.map(orig_c)
p['tipo']=p.red1.map(CORTO)+' vs '+p.red2.map(CORTO)
def eltxt(e,dm): 
    s=str(e) if e==e else ''
    return s+(f'  Ø{dm:.3f} m' if dm==dm and dm else '')
p['el1']=[eltxt(a,b) for a,b in zip(p.elemento1,p.diam1)]; p['el2']=[eltxt(a,b) for a,b in zip(p.elemento2,p.diam2)]
p['rede1']=p.red1+' – '+p.empresa1; p['rede2']=p.red2+' – '+p.empresa2
p['clas']=p.clasificacion.str.replace('Real: ','',regex=False).str.capitalize()
p['dist']=p.dist_min.round(3)
p['zona']=p.zona_apique.replace('', '—')
p['gest']='Abierto'; p['obs']=''
OFICIO={235,240,242}
os.makedirs('/tmp/th2',exist_ok=True)
def thumb(r):
    f=os.path.join(IMG,f'UE_{r.UE}',r.punto+'.jpg'); t=f'/tmp/th2/{r.punto}.jpg'
    if not os.path.exists(t):
        im=PImg.open(f).convert('RGB'); im.thumbnail((180,180)); im.save(t,quality=68)
    return t
def title(ws,t,s,logo_col):
    ws.sheet_view.showGridLines=False; ws.sheet_view.zoomScale=85
    ws['A1']=t; ws['A1'].font=fnt(13,True,NAVY); ws['A2']=s; ws['A2'].font=fnt(9,False,GRAYT)
    ws.row_dimensions[1].height=16.5; ws.row_dimensions[2].height=16.5
    lg=XImg(LOGO); lg.width=171; lg.height=45; ws.add_image(lg,f'{L(logo_col)}1')
def hdr(ws,r,names,h=45):
    for j,n in enumerate(names,1):
        c=ws.cell(r,j,n); c.font=fnt(9,True,'FFFFFF'); c.fill=fill(NAVY); c.alignment=CEN; c.border=BR
    ws.row_dimensions[r].height=h
def cell(ws,r,c,v,al=CEN,b=False,col=None,bg=None):
    x=ws.cell(r,c,v); x.font=fnt(9,b,col); x.alignment=al; x.border=BR
    if bg: x.fill=fill(bg)
    return x
def sect(ws,r,t):
    c=ws.cell(r,1,t); c.font=fnt(11,True,NAVY); ws.row_dimensions[r].height=20
def page(ws,rep=None,land=True):
    ws.page_setup.orientation='landscape' if land else 'portrait'; ws.page_setup.fitToWidth=1; ws.page_setup.fitToHeight=0
    ws.sheet_properties.pageSetUpPr.fitToPage=True; ws.page_margins.left=ws.page_margins.right=0.3
    ws.oddFooter.left.text='Termotécnica Coindustrial · Coordinación BIM WF6 – PLMB'; ws.oddFooter.left.size=7; ws.oddFooter.right.text='&P / &N'; ws.oddFooter.right.size=7
    if rep: ws.print_title_rows=rep
# ---------- columnas detalle ----------
COLS=[('Vista 3D',None,17),('ID punto','punto',11),('UE','UE_txt',8),('Abscisa','abscisa',9),('Costado','costado',10),('Entre calles','entre_calles',17),('Pila ref.','pila_ref',8),
('Tipo de interferencia','tipo',20),('Red 1 – Empresa','rede1',20),('Estado red 1','estado1',15),('Elemento 1','el1',26),('Red 2 – Empresa','rede2',20),('Estado red 2','estado2',15),('Elemento 2','el2',26),
('Clasificación','clas',20),('Origen del conflicto','origen_c',18),('Severidad','sev',9),('Distancia (m)\n(− = penetración)','dist',11),('Cota (msnm)','z',9),('Prof. aprox. (m)','prof_txt',8),
('Zona de apique','zona',9),('Alternativa preliminar de solución','alternativa_preliminar',48),('Responsable sugerido','responsable_sugerido',20),('Estado de gestión','gest',13),('Observaciones de campo','obs',24)]
def detalle(ws,q,r0,with_ue=True):
    cols=[c for c in COLS if with_ue or c[1]!='UE_txt']
    hdr(ws,r0,[c[0] for c in cols])
    for j,(_,_,w) in enumerate(cols,1): ws.column_dimensions[L(j)].width=w
    r=r0+1
    for _,x in q.iterrows():
        ws.row_dimensions[r].height=68
        for j,(n,k,_) in enumerate(cols,1):
            if n=='Vista 3D':
                cell(ws,r,j,None); place(ws,thumb(x),j,r,84,84,22,3); continue
            if n=='Ver imagen':
                c=cell(ws,r,j,'Abrir'); c.hyperlink=f'IMAGENES_PUNTOS\\UE_{x.UE}\\{x.punto}.jpg'; c.font=fnt(9,False,'0563C1','single'); continue
            v=x[k]
            if isinstance(v,(float,np.floating)): v=None if np.isnan(v) else round(float(v),3)
            al=LFT if k in('entre_calles','tipo','rede1','rede2','el1','el2','clas','origen_c','alternativa_preliminar','responsable_sugerido','obs') else CEN
            if k in('estado1','estado2'):
                t,bg,fg=EST[v]; cell(ws,r,j,t,al,True,fg,bg)
            elif k=='sev': cell(ws,r,j,v,al,True,SEV[v][1],SEV[v][0])
            elif k=='punto': cell(ws,r,j,v,al,True,NAVY)
            elif k=='gest': cell(ws,r,j,v,al,False,None,'FFFDE7')
            else: cell(ws,r,j,v,al)
        r+=1
    last=r-1
    ws.auto_filter.ref=f'A{r0}:{L(len(cols))}{last}'
    gi=[c[1] for c in cols].index('gest')+1
    dv=DataValidation(type='list',formula1='"Abierto,En verificación de campo,Solución propuesta,Resuelto,No aplica"',allow_blank=True); dv.add(f'{L(gi)}{r0+1}:{L(gi)}{last}'); ws.add_data_validation(dv)
    return last,len(cols)
wb=Workbook()
# =================== RESUMEN ===================
ws=wb.active; ws.title='Resumen por UE'
title(ws,'WF6 – Línea 1 Metro de Bogotá · Matriz BIM de interferencias de redes de servicios públicos','Av. Caracas K18+960 – K23+016 · UE 233 a 243 · Federado WF6_FED_COORD_V01 (NWD ML1 V52 + NWC ACC) · Clash Detective 25-nov-2026 · Corte 26-nov-2026',21)
H=['UE','BRT','Abscisa inicio','Abscisa fin','Longitud (m)','Descripción','Oficio CCT-1130','Puntos de interferencia','Choques reales','Severidad alta','Severidad media','Severidad baja','Diseño vs diseño','Proyectada / intervenida vs existente','Condición existente','Red bajo pavimento / EP','Sin estado en modelo','EAAB (ALC/ACU)','Enel (ELM/AP)','Vanti (gas)','Telecom. (ETB/Mov./Tigo)','Zonas de apique','Apiques prioridad alta','Puntos por cada 100 m']
hdr(ws,4,H)
W=[9,7,10,10,10,36,9,11,10,9,9,9,10,13,10,11,10,10,9,9,11,9,10,10]
for j,w in enumerate(W,1): ws.column_dimensions[L(j)].width=w
r=5
def ab(m): return f'K{int(m//1000)}+{int(m%1000):03d}'
for u,x in ue.iterrows():
    q=p[p.UE==u]; o=q.origen_c; z=q[q.zona_apique!='']
    emp=pd.concat([q.empresa1,q.empresa2])
    def ne(keys): return int(((q.empresa1.isin(keys))|(q.empresa2.isin(keys))).sum())
    vals=[f'{x.UE_BRT}/{u}',int(x.UE_BRT),ab(x.Abs_inicio_m),ab(x.Abs_fin_m),int(x.Abs_fin_m-x.Abs_inicio_m),x.Descripcion.replace(' - ',' – '),'Sí' if u in OFICIO else '',
      f"=COUNTIFS('Todos los puntos'!$C:$C,A{r})",int((R.UE==u).sum()),
      f"=COUNTIFS('Todos los puntos'!$C:$C,A{r},'Todos los puntos'!$Q:$Q,\"Alta\")",f"=COUNTIFS('Todos los puntos'!$C:$C,A{r},'Todos los puntos'!$Q:$Q,\"Media\")",f"=COUNTIFS('Todos los puntos'!$C:$C,A{r},'Todos los puntos'!$Q:$Q,\"Baja\")",
      int((o=='Diseño vs diseño').sum()),int(o.isin(['Proyectada vs existente','Intervenida vs existente']).sum()),int((o=='Condición existente').sum()),
      int(o.str.contains('bajo superficie').sum()),int(o.str.startswith('No concluyente').sum()),
      ne(['EAAB']),ne(['Enel','Enel (AP)']),ne(['Vanti']),ne(['ETB','Movistar','Tigo']),z.zona_apique.nunique(),z[z.sev=='Alta'].zona_apique.nunique(),f'=ROUND(H{r}/E{r}*100,1)']
    for j,v in enumerate(vals,1):
        c=cell(ws,r,j,v,LFT if j==6 else CEN,j in(8,))
        if u in OFICIO and j in(1,7): c.font=fnt(9,True,NAVY)
    r+=1
last=r-1
for j in range(1,25):
    c=cell(ws,r,j,None,CEN,True,None,TOT)
    if j==1: c.value='TOTAL'
    elif j==5 or 8<=j<=23: c.value=f'=SUBTOTAL(109,{L(j)}5:{L(j)}{last})'
    elif j==24: c.value=f'=ROUND(H{r}/E{r}*100,1)'
tot=r
ws.auto_filter.ref=f'A4:X{last}'; ws.freeze_panes='C5'
ws.cell(tot+1,1,'Filtre por UE, oficio o tramo: los totales se recalculan (SUBTOTAL). Una misma interferencia cuenta para las dos empresas involucradas.').font=fnt(8,False,GRAYT)
# ---------- hoja de datos del dashboard ----------
RS=ws
wd=wb.create_sheet('Datos dashboard')
title(wd,'Datos de los gráficos y del dashboard','Distribuciones generales del WF6 (4.280 puntos de interferencia reales)',12)
def auxtable(r0,c0,head,rows):
    for j,h in enumerate(head): cell(wd,r0,c0+j,h,CEN,True,'FFFFFF',NAVY)
    wd.row_dimensions[r0].height=30
    for i,row in enumerate(rows,1):
        for j,v in enumerate(row): cell(wd,r0+i,c0+j,v,LFT if j==0 else CEN)
    return r0+len(rows)
oc=p.origen_c.value_counts()
ordo=['Diseño vs diseño','Proyectada vs existente','Intervenida vs existente','Condición existente','Existente bajo superficie','Proyectada bajo superficie','Intervenida bajo superficie','No concluyente (sin estado)']
a1=4; e1=auxtable(a1,1,['Origen del conflicto','Puntos'],[(k,int(oc.get(k,0))) for k in ordo])
st=pd.concat([p.estado1,p.estado2]); st=st[st!='Superficie (vías/EP)'].value_counts()
a2=4; e2=auxtable(a2,4,['Estado de las redes involucradas','Elementos'],[(EST[k][0],int(st.get(k,0))) for k in ['Proyectada','Existente – mantener','Existente – intervenir','Existente – sin acción definida','Sin estado en modelo']])
cc=p.categoria_cruce.value_counts()
a3=4; e3=auxtable(a3,7,['Tipo de cruce','Puntos'],[(k,int(v)) for k,v in cc.items()])
sv=p.sev.value_counts()
a4=4; e4=auxtable(a4,10,['Severidad','Puntos'],[(k,int(sv.get(k,0))) for k in ['Alta','Media','Baja']])
tp=p.tipo.value_counts()
a5=16; e5=auxtable(a5,1,['Tipo de interferencia (par de redes)','Puntos'],[(k,int(v)) for k,v in tp.items()])
for col,w in zip('ABCDEFGHIJK',[34,10,3,30,10,3,30,10,3,12,10]): wd.column_dimensions[col].width=w
for k in range(1,wd.max_row+1):
    if wd.row_dimensions[k].height is None: wd.row_dimensions[k].height=15
# ---------- gráficos en el resumen ----------
ws=RS
BLUES=['14284B','253A5B','364B6C','475C7C','586E8C','68809C','8EA2BC','B4C4D8']
CW,CH=18.5,8.6
def bar(t,data_cols,cats,anchor,colors,stacked=True,ytitle='Puntos'):
    ch=BarChart(); ch.type='col'; ch.title=t
    if stacked: ch.grouping='stacked'; ch.overlap=100
    for c0 in data_cols: ch.add_data(Reference(ws,min_col=c0,min_row=4,max_row=last),titles_from_data=True)
    ch.set_categories(cats)
    for s_,col in zip(ch.series,colors): s_.graphicalProperties.solidFill=col; s_.graphicalProperties.line.noFill=True
    ch.y_axis.title=ytitle; ch.x_axis.title='UE (BRT)'; ch.width=CW; ch.height=CH; ch.legend.position='b'; ch.legend.overlay=False; ch.roundedCorners=False; ch.x_axis.delete=False; ch.y_axis.delete=False
    ch.y_axis.majorGridlines=None; ch.gapWidth=60
    ws.add_chart(ch,anchor)
catUE=Reference(ws,min_col=2,min_row=5,max_row=last)
R1=tot+3; R2=R1+19; R3=R2+19; R4=R3+19
bar('Puntos de interferencia por UE y severidad',[10,11,12],catUE,f'A{R1}',['1F3864','5B8CC9','BDD7EE'])
bar('Origen del conflicto por UE',[13,14,15,16,17],catUE,f'J{R1}',['14284B','364B6C','68809C','9DC3E6','C00000'])
bar('Puntos por empresa de servicios públicos y UE',[18,19,20,21],catUE,f'A{R2}',['1F3864','5B8CC9','9DC3E6','D9E1F2'],stacked=False)
bar('Zonas de apique por UE',[22,23],catUE,f'J{R2}',['1F3864','9DC3E6'],stacked=False,ytitle='Zonas')
def pie(t,c0,r0,r1,anchor,colors):
    ch=PieChart(); ch.title=t
    ch.add_data(Reference(wd,min_col=c0+1,min_row=r0,max_row=r1),titles_from_data=True); ch.set_categories(Reference(wd,min_col=c0,min_row=r0+1,max_row=r1))
    s_=ch.series[0]
    for i,col in enumerate(colors[:r1-r0]):
        pt=DataPoint(idx=i); pt.graphicalProperties.solidFill=col; pt.graphicalProperties.line.solidFill='FFFFFF'; s_.dPt.append(pt)
    s_.dLbls=DataLabelList(); s_.dLbls.showPercent=True; s_.dLbls.showVal=False; s_.dLbls.showCatName=False; s_.dLbls.showSerName=False; s_.dLbls.showLeaderLines=True
    ch.width=CW; ch.height=CH; ch.legend.position='r'; ch.legend.overlay=False; ch.roundedCorners=False
    ws.add_chart(ch,anchor)
pie('Origen del conflicto (WF6)',1,a1,e1,f'A{R3}',BLUES)
pie('Estado de las redes involucradas (WF6)',4,a2,e2,f'J{R3}',['548235','1F3864','C55A11','BF8F00','C00000'])
pie('Tipo de cruce (WF6)',7,a3,e3,f'A{R4}',BLUES)
pie('Severidad (WF6)',10,a4,e4,f'J{R4}',['C00000','FFC000','70AD47'])
page(ws)
# =================== TODOS LOS PUNTOS ===================
ws=wb.create_sheet('Todos los puntos')
title(ws,'Todos los puntos de interferencia reales – WF6 (4.280)','Una fila por punto · Vista 3D desde Navisworks · use los filtros de encabezado (UE, costado, tipo, estado, severidad, origen, zona de apique…)',24)
lr,nc=detalle(ws,p,4,True); ws.freeze_panes='C5'; page(ws,'4:4')
# =================== HOJAS POR UE ===================
TIP_ORDER=None
for u,x in ue.iterrows():
    q=p[p.UE==u]; ws=wb.create_sheet(f'UE {x.UE_BRT}-{u}')
    title(ws,f'UE {x.UE_BRT}/{u} – {x.Descripcion.replace(" - "," – ")} ({ab(x.Abs_inicio_m)} – {ab(x.Abs_fin_m)})',
          f'{len(q)} puntos de interferencia · {int((q.sev=="Alta").sum())} de severidad alta · {q.zona_apique.replace("",np.nan).nunique()} zonas de apique'+(' · UE objeto del oficio CCT-ENV-COR-2026-1130' if u in OFICIO else ''),23)
    # tabla 1: interferencias por tipo
    sect(ws,4,'1. Interferencias por tipo')
    hdr(ws,5,['Tipo de interferencia','Puntos','Alta','Media','Baja','Diseño vs diseño','Proyectada / interv. vs existente','Condición existente','Bajo pavimento / EP','Sin estado','Empresas involucradas'],36)
    g=q.groupby('tipo'); rr=6
    for tp,gq in sorted(g,key=lambda kv:-len(kv[1])):
        oo=gq.origen_c; emps=', '.join(sorted(set(gq.empresa1)|set(gq.empresa2)))
        vals=[tp,len(gq),int((gq.sev=='Alta').sum()),int((gq.sev=='Media').sum()),int((gq.sev=='Baja').sum()),int((oo=='Diseño vs diseño').sum()),int(oo.isin(['Proyectada vs existente','Intervenida vs existente']).sum()),int((oo=='Condición existente').sum()),int(oo.str.contains('bajo superficie').sum()),int(oo.str.startswith('No concluyente').sum()),emps]
        for j,v in enumerate(vals,1): cell(ws,rr,j,v,LFT if j in(1,11) else CEN,j==2)
        ws.row_dimensions[rr].height=26; rr+=1
    for j in range(1,12):
        c=cell(ws,rr,j,None,CEN,True,None,TOT)
        if j==1: c.value='TOTAL UE'
        elif 2<=j<=10: c.value=f'=SUM({L(j)}6:{L(j)}{rr-1})'
    ws.row_dimensions[rr].height=18
    for k in range(1,rr+3):
        if ws.row_dimensions[k].height is None: ws.row_dimensions[k].height=15
    rr+=2
    sect(ws,rr,'2. Detalle de interferencias con vista 3D (filtre por encabezado)'); rr+=1
    lr,nc=detalle(ws,q,rr,False)
    # ajustar ancho col A para tabla 1 y foto
    ws.column_dimensions['A'].width=20
    rp=lr+2; sect(ws,rp,'3. Perfil longitudinal de interferencias (cota del punto vs abscisa; pilas del viaducto)')
    im=XImg(f'out/perfiles/Perfil_UE{u}.png'); im.width=1350; im.height=468; ws.add_image(im,f'A{rp+1}')
    page(ws)
# =================== ZONAS DE APIQUE ===================
ws=wb.create_sheet('Zonas de apique')
z=p[p.zona_apique!=''].groupby('zona_apique').agg(UE=('UE_txt','first'),am=('abscisa_m','min'),abscisa=('abscisa','first'),costado=('costado','first'),entre=('entre_calles','first'),pila=('pila_ref','first'),
   puntos=('punto','size'),alta=('sev',lambda s:int((s=='Alta').sum())),ids=('punto',lambda s:', '.join(s)),
   emp=('empresa1',lambda s:', '.join(sorted((set(s)|set(p.loc[s.index,'empresa2']))-{'Termotécnica (vías)','Termotécnica (EP)'}))),
   prof=('prof_aprox_m',lambda s:round(float(s[(s>0)&(s<8)].median()),2) if ((s>0)&(s<8)).any() else None),x=('x','mean'),y=('y','mean')).reset_index().sort_values(['UE','am'])
z['prio']=np.where(z.alta>0,'Alta','Media / baja')
title(ws,'Plan de apiques y verificación de campo','Una zona = un apique manual que verifica todos los puntos cercanos (≤ 8 m) con red existente o sin estado · responde al numeral 2 del oficio CCT-ENV-COR-2026-1130 · las columnas amarillas se llenan en campo al ejecutar cada apique',16)
ZC=[('Zona','zona_apique',9),('UE','UE',9),('Abscisa','abscisa',9),('Costado','costado',10),('Entre calles','entre',18),('Pila ref.','pila',8),('Puntos','puntos',7),('Puntos alta','alta',7),('Prioridad','prio',10),('Empresas a convocar','emp',30),('Prof. aprox. (m)','prof',9),('X','x',11),('Y','y',11),('Puntos incluidos','ids',40),('Fecha apique','f',11),('Cota medida / hallazgo','res',22),('Registro fotográfico','foto',16)]
z['f']=z['res']=z['foto']=''
hdr(ws,4,[c[0] for c in ZC])
for j,(_,_,w) in enumerate(ZC,1): ws.column_dimensions[L(j)].width=w
ws.merge_cells('A3:N3'); c=ws['A3']; c.value='INFORMACIÓN DEL MODELO BIM (dónde excavar y qué se espera encontrar)'; c.font=fnt(9,True,'FFFFFF'); c.alignment=CEN
for j in range(1,15): ws.cell(3,j).fill=fill('5B8CC9'); ws.cell(3,j).border=BR
ws.merge_cells('O3:Q3'); c=ws['O3']; c.value='PARA DILIGENCIAR EN CAMPO (pendiente de ejecución)'; c.font=fnt(9,True,'7F6000'); c.alignment=CEN
for j in range(15,18): ws.cell(3,j).fill=fill('FFE699'); ws.cell(3,j).border=BR
ws.row_dimensions[3].height=22
for i,(_,x) in enumerate(z.iterrows(),5):
    for j,(_,k,_) in enumerate(ZC,1):
        v=x[k]; v=round(float(v),2) if isinstance(v,(float,np.floating)) and not np.isnan(v) else (None if isinstance(v,float) else v)
        if k=='prio': cell(ws,i,j,v,CEN,True,*( ('9C0006','FFC7CE') if v=='Alta' else ('9C5700','FFEB9C')))
        elif k in('f','res','foto'): cell(ws,i,j,v,CEN,False,None,'FFFDE7')
        else: cell(ws,i,j,v,LFT if k in('entre','emp','ids') else CEN,k=='zona_apique')
    ws.row_dimensions[i].height=30
ws.auto_filter.ref=f'A4:{L(len(ZC))}{4+len(z)}'; ws.freeze_panes='C5'; page(ws,'4:4')
# =================== HALLAZGOS ===================
ws=wb.create_sheet('Hallazgos de los modelos')
title(ws,'Hallazgos de calidad de los modelos BIM recibidos','Condicionan la confiabilidad del análisis · se solicitan a ML1 para la siguiente versión de los modelos',6)
HH=[('Modelos 541 de Calle 72 sin parámetro Element_status','6000-541-ALC, 6210-541-ALC, 6210-541-ACU, parte de 6230-541-HID','235 puntos no concluyentes en UE 234–235','Diligenciar Element_status','ML1'),
('Zanjas y rellenos modelados como sólidos','Modelos 541 (PLU_EXC_*, *_FILL, RELLENO_RECEBO)','3.190 choques falsos que deben depurarse','Separar excavaciones en un modelo o fase aparte','ML1'),
('Ortografía inconsistente de parámetros','"Rebuild 100%" / "Rebuild100%"; "Interference_number" / "Interference_Number"; "Diameter" / "DIAMETER"','16 variantes de estado; dificulta filtros automáticos','Normalizar según BEP/EIR','ML1'),
('Cobertura parcial de redes de telecomunicaciones','6240-541-TEL-0001/0002/0003 (solo Calle 72)','Telecom. sin analizar en UE 233 y 236–243','Entregar modelos TEL del WF6 completo','ML1'),
('Cobertura parcial de pavimento y espacio público','2120-PAV / 2220-URP (solo IE16)','Recubrimiento verificable solo en UE 234–238','Entregar modelos de vías y EP del tramo completo','ML1'),
('Ductos de energía modelados como armazón estructural','6200-916-ELM-0001 (DRU_SFR_CONDUIT)','Categoría incorrecta; afecta búsquedas y cantidades','Corregir categoría','ML1'),
('Red de gas mayormente "Existente sin acción definida"','6230-916-GAS','87 % del gas sin acción definida (mantener / retirar / trasladar)','Definir acción con Vanti','ML1 / Vanti'),
('Vínculos anidados y circulares; error al abrir subproyectos','1100-215 ↔ 1150-215; 0000-217-EST','Riesgo de duplicidad de versiones','Depurar vínculos','ML1'),
('Modelos en el NWD oficial que no están en ACC','1100-315 / 1100-316 (NWD V52)','Trazabilidad de versiones','Publicar en ACC','ML1')]
hdr(ws,4,['N.º','Hallazgo','Modelo(s)','Impacto en el análisis','Acción solicitada','Responsable'],30)
for i,h_ in enumerate(HH,5):
    for j,v in enumerate((i-4,)+h_,1): cell(ws,i,j,v,LFT if j>1 else CEN)
    ws.row_dimensions[i].height=30
for j,w in enumerate([6,40,42,38,34,12],1): ws.column_dimensions[L(j)].width=w
page(ws)
wb.move_sheet('Datos dashboard',offset=len(wb.sheetnames)-1-wb.sheetnames.index('Datos dashboard'))
for w in wb.worksheets:
    for k in range(1,w.max_row+1):
        if w.row_dimensions[k].height is None: w.row_dimensions[k].height=15
wb.save('out/Matriz_BIM_Interferencias_WF6_V03.xlsx'); print('ok')
