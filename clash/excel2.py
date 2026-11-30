import pandas as pd,numpy as np,os,sys
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.utils import get_column_letter as L
from openpyxl.drawing.image import Image as XImg
from openpyxl.worksheet.table import Table,TableStyleInfo
from openpyxl.chart import BarChart,Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.worksheet.datavalidation import DataValidation
from PIL import Image as PImg
IMGDIR=sys.argv[1] if len(sys.argv)>1 else None
p=pd.read_pickle('puntos.pkl'); t=pd.read_pickle('termo_cruce.pkl'); ue=pd.read_csv('UE_BRT_MIXTOS_WF6.csv').set_index('UE_MIXTOS')
d=pd.read_pickle('clashes_v02_ue.pkl'); R=d[d.clasificacion.str.startswith('Real')]
p['tramo']=p.UE.map(ue.Descripcion); p=p.sort_values(['UE','abscisa_m']).reset_index(drop=True)
# ---------- marca Termotécnica ----------
F='Arial'; IND='5469AA'; TEAL='0195AF'; GRAY='9E9C9C'; DARK='2A292C'; T_IND='E3E7F3'; T_TEAL='D9F0F4'; T_GRAY='F2F2F2'
fill=lambda c:PatternFill('solid',fgColor=c)
side=Side(style='thin',color='BFBFBF'); BR=Border(left=side,right=side,top=side,bottom=side)
def fnt(sz=9,b=False,c=DARK,i=False): return Font(name=F,size=sz,bold=b,color=c,italic=i)
CEN=Alignment(horizontal='center',vertical='center',wrap_text=True); LEFT=Alignment(horizontal='left',vertical='center',wrap_text=True); TOPL=Alignment(horizontal='left',vertical='top',wrap_text=True)
# estados: sigla, color
EST={'Proyectada':('PRY','C6EFCE','006100'),'Existente – mantener':('EX-M','DDEBF7','1F4E78'),'Existente – intervenir':('EX-I','FCE4D6','833C0B'),
     'Existente – sin acción definida':('EX-SD','FFF2CC','7F6000'),'Sin estado en modelo':('S/E','F8CBAD','9C0006'),'Superficie (vías/EP)':('SUP','EDEDED','404040')}
SEV={'Alta':('C00000','FFFFFF'),'Media':('FFC000','2A292C'),'Baja':('70AD47','FFFFFF')}
ORI={'Diseño vs diseño':'PRY vs PRY','Diseño vs existente: red proyectada':'PRY vs EX','Diseño vs existente: red intervenida':'EX-I vs EX','Condición existente':'EX vs EX','Red existente que permanece':'EX bajo sup.','Diseño: red proyectada':'PRY bajo sup.','Diseño: red existente intervenida':'EX-I bajo sup.','No concluyente':'S/E'}
def sig(e): return EST.get(e,('?','FFFFFF',DARK))[0]
p['comb']=[f'{sig(a)} vs {sig(b)}' for a,b in zip(p.estado1,p.estado2)]
p['gestion']='Abierto'
CODE='WF6-BIM-MI-001'; VER='02'; FECHA='26-11-2026'
LOGO='out/logo_termo.png'
def header(ws,title,sub,ncols,top=1):
    ws.sheet_view.showGridLines=False
    ws.row_dimensions[top].height=24; ws.row_dimensions[top+1].height=24; ws.row_dimensions[top+2].height=24
    c0=max(ncols-2,6)
    ws.merge_cells(start_row=top,start_column=1,end_row=top+2,end_column=2)
    img=XImg(LOGO); img.height=68; img.width=104; ws.add_image(img,f'A{top}')
    ws.merge_cells(start_row=top,start_column=3,end_row=top+1,end_column=c0-1)
    c=ws.cell(top,3,title); c.font=fnt(13,True,IND); c.alignment=CEN
    ws.merge_cells(start_row=top+2,start_column=3,end_row=top+2,end_column=c0-1)
    c=ws.cell(top+2,3,sub); c.font=fnt(9,False,'595959',True); c.alignment=CEN
    for k,(a,b) in enumerate([('Código:',CODE),('Versión:',VER),('Fecha:',FECHA)]):
        ca=ws.cell(top+k,c0,a); cb=ws.cell(top+k,c0+1,b); ca.font=fnt(9,True); cb.font=fnt(9); ca.alignment=cb.alignment=CEN
    for r in range(top,top+3):
        for cc in range(1,c0+2): ws.cell(r,cc).border=BR
    # franja de marca
    for cc in range(1,max(ncols,c0+1)+1):
        ws.cell(top+3,cc).fill=fill(TEAL); ws.cell(top+4,cc).fill=fill(IND)
    ws.row_dimensions[top+3].height=4; ws.row_dimensions[top+4].height=4
    return top+6
def page(ws,rows_repeat=None,landscape=True):
    ws.page_setup.orientation='landscape' if landscape else 'portrait'; ws.page_setup.paperSize=ws.PAPERSIZE_LETTER if False else 1
    ws.page_setup.fitToWidth=1; ws.page_setup.fitToHeight=0; ws.sheet_properties.pageSetUpPr.fitToPage=True
    ws.page_margins.left=ws.page_margins.right=0.4; ws.page_margins.top=0.5; ws.page_margins.bottom=0.6
    ws.oddFooter.left.text='Termotécnica Coindustrial S.A.S. · Residencia BIM WF6 – PLMB'; ws.oddFooter.left.size=7
    ws.oddFooter.right.text='Página &P de &N'; ws.oddFooter.right.size=7
    if rows_repeat: ws.print_title_rows=rows_repeat
def hrow(ws,r,names,color=IND,h=34):
    for j,n in enumerate(names,1):
        c=ws.cell(r,j,n); c.font=fnt(9,True,'FFFFFF'); c.fill=fill(color); c.alignment=CEN; c.border=BR
    ws.row_dimensions[r].height=h
def kpi(ws,r,c,label,val,color,w=2):
    ws.merge_cells(start_row=r,start_column=c,end_row=r,end_column=c+w-1); ws.merge_cells(start_row=r+1,start_column=c,end_row=r+1,end_column=c+w-1)
    a=ws.cell(r,c,val); a.font=fnt(20,True,'FFFFFF'); a.fill=fill(color); a.alignment=CEN
    b=ws.cell(r+1,c,label); b.font=fnt(8,True,'FFFFFF'); b.fill=fill(color); b.alignment=CEN
    for cc in range(c,c+w): ws.cell(r,cc).fill=fill(color); ws.cell(r+1,cc).fill=fill(color)
    ws.row_dimensions[r].height=30; ws.row_dimensions[r+1].height=26
OFICIO={235,240,242}
wb=Workbook()
# ================= RESUMEN =================
ws=wb.active; ws.title='RESUMEN'
NC=20
r=header(ws,'MATRIZ DE INTERFERENCIAS DE REDES DE SERVICIOS PÚBLICOS – COORDINACIÓN BIM','Frente de Trabajo 6 (WF6) · Primera Línea del Metro de Bogotá · Av. Caracas K18+960 – K23+016 · UE 233 a 243',NC)
pts_alta=int((p.sev=='Alta').sum()); nz=p.zona_apique.replace('',np.nan).nunique()
kpis=[('PUNTOS DE INTERFERENCIA REALES',len(p),IND),('CHOQUES REALES (NAVISWORKS)',len(R),TEAL),('PUNTOS SEVERIDAD ALTA',pts_alta,'C00000'),('ZONAS DE APIQUE PRIORIZADAS',nz,'7F7F7F'),('REGISTROS TERMOTÉCNICA VERIFICADOS','107 / 107',IND),('PUNTOS ALTA NO REPORTADOS (SEP-2026)',int(((~p.reportado_termo)&(p.sev=='Alta')).sum()),TEAL)]
for k,(a,v,col) in enumerate(kpis): kpi(ws,r,1+k*3,a,v,col,3)
r+=3
c=ws.cell(r,1,'1. RESUMEN POR UNIDAD DE EJECUCIÓN'); c.font=fnt(11,True,IND); r+=1
# encabezado de grupos
groups=[(1,5,'UNIDAD DE EJECUCIÓN',IND),(6,10,'MAGNITUD Y SEVERIDAD',TEAL),(11,15,'ORIGEN DEL CONFLICTO (según Element_status)',IND),(16,17,'GESTIÓN DE CAMPO',TEAL),(18,20,'CONTRASTE INFORMES TERMOTÉCNICA (SEP-2026)',IND)]
for a,b,txt,col in groups:
    ws.merge_cells(start_row=r,start_column=a,end_row=r,end_column=b); c=ws.cell(r,a,txt); c.font=fnt(8,True,'FFFFFF'); c.fill=fill(col); c.alignment=CEN
    for cc in range(a,b+1): ws.cell(r,cc).fill=fill(col); ws.cell(r,cc).border=BR
r+=1
names=['UE (BRT/Mixtos)','Tramo','Abscisa inicio','Abscisa fin','Oficio CCT-1130','Puntos reales','Choques reales','Alta','Media','Baja','PRY vs PRY (diseño)','PRY / EX-I vs EX (diseño vs existente)','EX vs EX (condición existente)','Red bajo pavimento / EP','Sin estado (no concluyente)','Zonas de apique','Apiques prioridad 1','Registros Termotécnica','Puntos en tramos reportados','Puntos ALTA no reportados']
hrow(ws,r,names,DARK,48); hdr_row=r; r+=1
# Todos_los_puntos column letters (se definen abajo) -> usar COUNTIFS
first=r
for u,rr in ue.iterrows():
    q=p[p.UE==u]; o=q.origen; z=q[q.zona_apique!='']
    vals=[f'{rr.UE_BRT}/{u}',rr.Descripcion,rr.Abscisa_inicio,rr.Abscisa_fin,'SÍ' if u in OFICIO else '—',
      f'=COUNTIFS(PUNTOS!$B:$B,"{rr.UE_BRT}/{u}")',int((R.UE==u).sum()),
      f'=COUNTIFS(PUNTOS!$B:$B,"{rr.UE_BRT}/{u}",PUNTOS!$Z:$Z,"Alta")',f'=COUNTIFS(PUNTOS!$B:$B,"{rr.UE_BRT}/{u}",PUNTOS!$Z:$Z,"Media")',f'=COUNTIFS(PUNTOS!$B:$B,"{rr.UE_BRT}/{u}",PUNTOS!$Z:$Z,"Baja")',
      int(o.str.startswith('Diseño vs diseño').sum()),int(o.str.startswith('Diseño vs existente').sum()),int(o.str.startswith('Condición').sum()),
      int((o.str.startswith('Red existente que permanece')|o.str.startswith('Diseño: ')).sum()),int(o.str.startswith('No concluyente').sum()),
      z.zona_apique.nunique(),z[z.sev=='Alta'].zona_apique.nunique(),int((t.UE==u).sum()),int(q.reportado_termo.sum()),int(((~q.reportado_termo)&(q.sev=='Alta')).sum())]
    for j,v in enumerate(vals,1):
        c=ws.cell(r,j,v); c.font=fnt(9,u in OFICIO); c.border=BR; c.alignment=CEN if j!=2 else LEFT
        c.fill=fill(T_IND if u in OFICIO else ('FFFFFF' if (r-first)%2==0 else T_GRAY))
    r+=1
last=r-1
ws.cell(r,1,'TOTAL WF6').font=fnt(9,True,'FFFFFF')
for j in range(1,21):
    c=ws.cell(r,j); c.fill=fill(IND); c.border=BR; c.font=fnt(9,True,'FFFFFF'); c.alignment=CEN
    if j>=6: c.value=f'=SUM({L(j)}{first}:{L(j)}{last})'
tot=r; r+=2
for j,w in enumerate([12,30,10,10,9,9,9,7,7,7,10,12,11,10,10,9,9,10,10,10],1): ws.column_dimensions[L(j)].width=w
# gráficos
ch=BarChart(); ch.type='col'; ch.grouping='stacked'; ch.overlap=100; ch.title='Puntos reales por UE y severidad'
ch.add_data(Reference(ws,min_col=8,max_col=10,min_row=hdr_row,max_row=last),titles_from_data=True); ch.set_categories(Reference(ws,min_col=1,min_row=first,max_row=last))
for s,col in zip(ch.series,['C00000','FFC000','70AD47']): s.graphicalProperties.solidFill=col; s.graphicalProperties.line.noFill=True
ch.height=8; ch.width=17; ch.y_axis.title='Puntos'; ch.legend.position='b'; ch.roundedCorners=False; ch.legend.overlay=False; ch.x_axis.delete=False; ch.y_axis.delete=False
ws.add_chart(ch,f'A{r}')
ch2=BarChart(); ch2.type='bar'; ch2.grouping='stacked'; ch2.overlap=100; ch2.title='Origen del conflicto por UE'
ch2.add_data(Reference(ws,min_col=11,max_col=15,min_row=hdr_row,max_row=last),titles_from_data=True); ch2.set_categories(Reference(ws,min_col=1,min_row=first,max_row=last))
for s,col in zip(ch2.series,['006100','2E75B6','7F7F7F',TEAL,'C00000']): s.graphicalProperties.solidFill=col; s.graphicalProperties.line.noFill=True
ch2.height=8; ch2.width=17; ch2.legend.position='b'; ch2.roundedCorners=False; ch2.legend.overlay=False; ch2.x_axis.delete=False; ch2.y_axis.delete=False
ws.add_chart(ch2,f'K{r}')
r+=17
c=ws.cell(r,1,'2. PUNTOS POR EMPRESA DE SERVICIOS Y UE (un punto cuenta para las dos empresas involucradas)'); c.font=fnt(11,True,IND); r+=1
emp=pd.concat([p[['UE_txt','empresa1']].set_axis(['UE','e'],axis=1),p[['UE_txt','empresa2']].set_axis(['UE','e'],axis=1)],ignore_index=True)
ct=pd.crosstab(emp.UE,emp.e)
order=['EAAB','Enel','Enel (AP)','Vanti','ETB','Movistar','Tigo','Termotécnica (vías)','Termotécnica (EP)']; ct=ct[[c for c in order if c in ct]]
hrow(ws,r,['UE']+list(ct.columns),TEAL,30); r+=1
for u,row in ct.iterrows():
    ws.cell(r,1,u).font=fnt(9,True)
    for j,v in enumerate(row,2): c=ws.cell(r,j,int(v)); c.font=fnt(9); c.alignment=CEN
    for j in range(1,len(ct.columns)+2): ws.cell(r,j).border=BR
    r+=1
r+=1
c=ws.cell(r,1,'3. CONVENCIONES'); c.font=fnt(11,True,IND); r+=1
for k,(e,(s,bg,fg)) in enumerate(EST.items()):
    a=ws.cell(r,1,s); a.font=fnt(9,True,fg); a.fill=fill(bg); a.alignment=CEN; a.border=BR
    ws.merge_cells(start_row=r,start_column=2,end_row=r,end_column=6); b=ws.cell(r,2,{'PRY':'Red proyectada (New / Nuevo / Proyectado)','EX-M':'Red existente que se mantiene (Existing-Mantener)','EX-I':'Red existente intervenida: reconstruir 25/50/100 %, renivelar, aumentar','EX-SD':'Red existente sin acción definida en el modelo (Existing-Existente)','S/E':'Elemento sin parámetro de estado en el modelo (modelos Calle 72)','SUP':'Superficie: pavimento o espacio público (Termotécnica)'}[s]); b.font=fnt(9)
    if k<3:
        sv=list(SEV)[k]; c1=ws.cell(r,8,sv); c1.fill=fill(SEV[sv][0]); c1.font=fnt(9,True,SEV[sv][1]); c1.alignment=CEN
        ws.merge_cells(start_row=r,start_column=9,end_row=r,end_column=14)
        ws.cell(r,9,['Penetración ≥ 0,10 m o separación a gas < 0,10 m','Penetración 0,02–0,10 m o separación a gas 0,10–0,20 m','Penetración < 0,02 m o separación a gas 0,20–0,30 m'][k]).font=fnt(9)
    r+=1
r+=1
c=ws.cell(r,1,'4. NOTAS DE LECTURA'); c.font=fnt(11,True,IND); r+=1
notes=['Punto de interferencia: agrupación de choques de una misma prueba a ≤ 1 m (p. ej., un banco de ductos genera varios choques en un mismo cruce). Cada punto tiene una imagen representativa (choque de mayor penetración).',
'Choques reales: interferencia física red-red, separación a gas < 0,30 m (NTC 3728 / EPLMB-EML-E6-RGA-0001), contacto con gas y recubrimiento insuficiente bajo vía/andén. Se excluyen 11.564 choques esperados (cámaras, postes y luminarias que llegan a superficie) y 3.190 de zanjas/rellenos modelados como sólidos.',
'Estado de cada elemento tomado del parámetro Element_status-Estado_del_elemento de los modelos ML1. Los elementos marcados "Remove/Retirar" no se incluyen en las pruebas.',
'UE por polígono oficial (plano base WF6); abscisa por proyección sobre el eje abscisado; pila de referencia por la cuadrícula del modelo; calles por nomenclatura vial del plano.',
'Cobertura: los modelos TEL (ETB, Movistar, Tigo) cubren solo UE 234–235 y el de pavimento UE 234–238. La ausencia de choques en otras UE no implica ausencia de interferencia.',
'Profundidad aproximada = superficie estimada del modelo de vías/EP − cota del punto. Es referencial y debe confirmarse con apique y topografía.',
'Las alternativas de solución son orientaciones de coordinación BIM; no sustituyen el ajuste de diseño ni la no objeción de ML1 y de las empresas de servicios públicos.']
for s in notes:
    ws.merge_cells(start_row=r,start_column=1,end_row=r,end_column=NC); c=ws.cell(r,1,'• '+s); c.font=fnt(9); c.alignment=TOPL; ws.row_dimensions[r].height=26; r+=1
ws.freeze_panes=None; page(ws)
# ================= columnas de puntos =================
GRP=[('IDENTIFICACIÓN Y LOCALIZACIÓN',IND,['punto','UE_txt','abscisa','costado','entre_calles','calle_cercana','pila_ref']),
     ('ELEMENTO 1',TEAL,['red1','empresa1','estado1','elemento1','codigo1','diam1','mat1']),
     ('ELEMENTO 2',TEAL,['red2','empresa2','estado2','elemento2','codigo2','diam2','mat2']),
     ('ANÁLISIS DE LA INTERFERENCIA',IND,['comb','test','clasificacion','origen','sev','dist_min','n_choques','z','prof_txt','interf1','interf2']),
     ('GESTIÓN Y SOLUCIÓN',DARK,['rep','zona_apique','apique_recomendado','alternativa_preliminar','responsable_sugerido','gestion','obs_campo']),
     ('TRAZABILIDAD NAVISWORKS',GRAY,['choque_rep','guid_rep','x','y','img_link'])]
LAB={'punto':'ID punto','UE_txt':'UE','abscisa':'Abscisa','costado':'Costado','entre_calles':'Entre calles','calle_cercana':'Calle más cercana','pila_ref':'Pila ref.',
'red1':'Red','empresa1':'Empresa','estado1':'Estado (Element_status)','elemento1':'Elemento','codigo1':'Código elemento','diam1':'Ø (m)','mat1':'Material',
'red2':'Red','empresa2':'Empresa','estado2':'Estado (Element_status)','elemento2':'Elemento','codigo2':'Código elemento','diam2':'Ø (m)','mat2':'Material',
'comb':'Estados (1 vs 2)','test':'Prueba clash','clasificacion':'Clasificación','origen':'Origen del conflicto','sev':'Severidad','dist_min':'Distancia mín. (m) (− = penetración)','n_choques':'N.º choques','z':'Cota (msnm)','prof_txt':'Prof. aprox. (m)','interf1':'Interf. AT13 (1)','interf2':'Interf. AT13 (2)',
'rep':'Reportado Termotécnica sep-2026','zona_apique':'Zona de apique','apique_recomendado':'Apique recomendado','alternativa_preliminar':'Alternativa preliminar de solución','responsable_sugerido':'Responsable sugerido','gestion':'Estado de gestión','obs_campo':'Observaciones de campo',
'choque_rep':'Choque (Navisworks)','guid_rep':'GUID','x':'X','y':'Y','img_link':'Imagen'}
W={'punto':11,'UE_txt':8,'abscisa':9,'costado':10,'entre_calles':17,'calle_cercana':10,'pila_ref':8,'red1':13,'empresa1':10,'estado1':12,'elemento1':22,'codigo1':20,'diam1':6,'mat1':12,
'red2':13,'empresa2':10,'estado2':12,'elemento2':22,'codigo2':20,'diam2':6,'mat2':12,'comb':11,'test':15,'clasificacion':20,'origen':28,'sev':8,'dist_min':9,'n_choques':7,'z':9,'prof_txt':8,'interf1':12,'interf2':12,
'rep':11,'zona_apique':9,'apique_recomendado':11,'alternativa_preliminar':55,'responsable_sugerido':20,'gestion':11,'obs_campo':25,'choque_rep':11,'guid_rep':14,'x':11,'y':11,'img_link':10}
p['rep']=np.where(p.reportado_termo,'Sí','No'); p['obs_campo']=''
p['img_link']=''
ORDER=[k for _,_,ks in GRP for k in ks]
def write_points(ws,q,r0,with_img,tname):
    c0=1
    if with_img:
        ws.merge_cells(start_row=r0,start_column=1,end_row=r0,end_column=1); cc=ws.cell(r0,1,'IMAGEN'); cc.font=fnt(8,True,'FFFFFF'); cc.fill=fill(DARK); cc.alignment=CEN; c0=2
    col=c0
    for g,colr,ks in GRP:
        ws.merge_cells(start_row=r0,start_column=col,end_row=r0,end_column=col+len(ks)-1)
        cc=ws.cell(r0,col,g); cc.font=fnt(8,True,'FFFFFF'); cc.alignment=CEN
        for k in range(col,col+len(ks)): ws.cell(r0,k).fill=fill(colr); ws.cell(r0,k).border=BR
        col+=len(ks)
    ws.row_dimensions[r0].height=18
    hdr=(['Vista 3D'] if with_img else [])+[LAB[k] for k in ORDER]
    hrow(ws,r0+1,hdr,DARK,40)
    if with_img: ws.column_dimensions['A'].width=19
    for j,k in enumerate(ORDER,c0): ws.column_dimensions[L(j)].width=W[k]
    rr=r0+2
    for _,r in q.iterrows():
        for j,k in enumerate(ORDER,c0):
            v=r[k]
            if isinstance(v,float) and np.isnan(v): v=None
            if k in('x','y','z') and v is not None: v=round(float(v),3)
            if k=='dist_min' and v is not None: v=round(float(v),3)
            if k=='img_link':
                v='Ver imagen'; c=ws.cell(rr,j,v); c.hyperlink=r.img_file.replace('/','\\'); c.font=Font(name=F,size=9,color='0563C1',underline='single'); c.border=BR; c.alignment=CEN; continue
            c=ws.cell(rr,j,v); c.font=fnt(9); c.border=BR; c.alignment=LEFT if k in('alternativa_preliminar','origen','clasificacion','elemento1','elemento2','entre_calles','responsable_sugerido','obs_campo') else CEN
            if k in('estado1','estado2') and v in EST: c.fill=fill(EST[v][1]); c.font=fnt(9,True,EST[v][2])
            if k=='sev' and v in SEV: c.fill=fill(SEV[v][0]); c.font=fnt(9,True,SEV[v][1])
            if k=='punto': c.font=fnt(9,True,IND)
            if k=='gestion': c.fill=fill('FFF2CC')
        if with_img:
            f=os.path.join(IMGDIR,'UE_%d'%r.UE,r.punto+'.jpg')
            if os.path.exists(f):
                th=f'/tmp/th/{r.punto}.jpg'
                if not os.path.exists(th):
                    os.makedirs('/tmp/th',exist_ok=True); im=PImg.open(f).convert('RGB'); im.thumbnail((240,240)); im.save(th,quality=72)
                xi=XImg(th); xi.width=120; xi.height=120; ws.add_image(xi,f'A{rr}')
            ws.row_dimensions[rr].height=93
            ws.cell(rr,1).border=BR
        rr+=1
    last=rr-1
    tb=Table(displayName=tname,ref=f'{L(1)}{r0+1}:{L(c0+len(ORDER)-1)}{last}')
    tb.tableStyleInfo=TableStyleInfo(name='TableStyleLight15',showRowStripes=False); ws.add_table(tb)
    dv=DataValidation(type='list',formula1='"Abierto,En verificación de campo,Solución propuesta,Resuelto,No aplica"',allow_blank=True)
    gc=c0+ORDER.index('gestion'); dv.add(f'{L(gc)}{r0+2}:{L(gc)}{last}'); ws.add_data_validation(dv)
    ws.freeze_panes=ws.cell(r0+2,c0+1)
    return last
# ================= hojas por UE =================
for u,rr in ue.iterrows():
    q=p[p.UE==u]; nm=f'UE {rr.UE_BRT}-{u}'
    ws=wb.create_sheet(nm)
    ncols=len(ORDER)+1
    r=header(ws,f'UNIDAD DE EJECUCIÓN {rr.UE_BRT}/{u} – {rr.Descripcion.upper()}',f'{rr.Abscisa_inicio} a {rr.Abscisa_fin}'+(' · UE objeto del oficio CCT-ENV-COR-2026-1130' if u in OFICIO else '')+' · Matriz BIM de interferencias de redes',18)
    z=q[q.zona_apique!='']
    ks=[('PUNTOS REALES',len(q),IND),('SEVERIDAD ALTA',int((q.sev=='Alta').sum()),'C00000'),('DISEÑO vs DISEÑO',int(q.origen.str.startswith('Diseño vs diseño').sum()),'006100'),('DISEÑO vs EXISTENTE',int(q.origen.str.startswith('Diseño vs existente').sum()),'2E75B6'),('ZONAS DE APIQUE',z.zona_apique.nunique(),'7F7F7F'),('REGISTROS TERMOTÉCNICA',int((t.UE==u).sum()),TEAL)]
    for k,(a,v,col) in enumerate(ks): kpi(ws,r,2+k*3,a,v,col,3)
    r+=3
    c=ws.cell(r,2,'PERFIL LONGITUDINAL DE INTERFERENCIAS (cota del punto vs abscisa; pilas del viaducto; franjas amarillas = tramos reportados por Termotécnica en sep-2026)'); c.font=fnt(9,True,IND); r+=1
    im=XImg(f'out/perfiles/Perfil_UE{u}.png'); im.width=1400; im.height=485; ws.add_image(im,f'B{r}')
    r+=26
    write_points(ws,q,r,IMGDIR is not None,f'T_UE{u}')
    page(ws,f'{r+1}:{r+1}')
# ================= PUNTOS (maestra) =================
ws=wb.create_sheet('PUNTOS',1)
r=header(ws,'MATRIZ MAESTRA – TODOS LOS PUNTOS DE INTERFERENCIA REALES (4.280)','Hoja de datos para filtros, tablas dinámicas y dashboard · una fila por punto',18)
write_points(ws,p,r,False,'T_PUNTOS'); page(ws,f'{r+1}:{r+1}')
# check column letters used in COUNTIFS
print('UE col',L(ORDER.index('UE_txt')+1),'sev col',L(ORDER.index('sev')+1))
# ================= CRUCE TERMOTÉCNICA =================
ws=wb.create_sheet('VERIF. INFORMES SEP-2026')
tc=[('UE','UE'),('Comunicado','com'),('Archivo fuente','archivo'),('Pila(s)','pila_txt'),('Abscisa reportada','abscisa_txt'),('Abscisa real por pila','abs_k'),('Desfase (m)','dif_abs_m'),('Redes reportadas','redes'),('Descripción reportada','descripcion'),('Nivel reportado','nivel'),
('Verificación BIM','verificacion_BIM'),('Puntos del modelo en el tramo','n_puntos_modelo'),('De ellos alta','n_alta_modelo'),('Empresas involucradas (modelo)','empresas_modelo'),('Observación del coordinador BIM','obs')]
t['abs_k']=t.abs_pila_m.map(lambda m:f'K{int(m//1000)}+{int(round(m%1000))%1000:03d}' if m==m else '')
t['com']=np.where(t.UE.isin(OFICIO),'CS-0000069 (15-sep)','CS-0000071 (23-sep)')
def obs(r):
    o=[]
    if r.dif_abs_m==r.dif_abs_m and abs(r.dif_abs_m)>50: o.append(f'Abscisa reportada desfasada {abs(r.dif_abs_m):.0f} m respecto a la pila; usar la abscisa del modelo')
    if r.nivel=='SIN ASIGNAR': o.append('Sin nivel en la fuente; el modelo permite calificarlo')
    if r.n_alta_modelo>0 and r.nivel in('BAJA','MEDIA'): o.append(f'Nivel reportado inferior al del modelo ({r.n_alta_modelo} puntos de severidad alta en el tramo)')
    return '; '.join(o) or 'Conforme: el modelo confirma interferencias en el tramo'
t['obs']=t.apply(obs,axis=1)
r=header(ws,'VERIFICACIÓN BIM DE LOS INFORMES REMITIDOS EN SEPTIEMBRE DE 2026','Comunicados CS-0000069 (UE 235, 240, 242) y CS-0000071 (UE 236–239, 241, 243) · ubicación por pila del viaducto y contraste con el modelo 3D (±15 m)',len(tc))
hrow(ws,r,[a for a,_ in tc],IND,40); r0=r+1
for i,(_,x) in enumerate(t.sort_values(['UE','abs_pila_m']).iterrows()):
    for j,(_,k) in enumerate(tc,1):
        v=x[k]; v=None if isinstance(v,float) and np.isnan(v) else (int(round(v)) if isinstance(v,(float,np.floating)) else v)
        c=ws.cell(r0+i,j,v); c.font=fnt(8); c.border=BR; c.alignment=TOPL
        if k=='obs': c.fill=fill('C6EFCE' if v.startswith('Conforme') else 'FFF2CC')
        if k=='dif_abs_m' and v is not None and abs(v)>50: c.fill=fill('F8CBAD')
for j,w in enumerate([6,14,22,14,13,11,8,38,60,9,16,9,8,30,42],1): ws.column_dimensions[L(j)].width=w
ws.freeze_panes=ws.cell(r0,5); page(ws,f'{r}:{r}')
# ================= ZONAS DE APIQUE =================
ws=wb.create_sheet('ZONAS DE APIQUE')
z=p[p.zona_apique!=''].groupby('zona_apique').agg(UE=('UE_txt','first'),abscisa=('abscisa','first'),am=('abscisa_m','min'),costado=('costado','first'),entre_calles=('entre_calles','first'),pila=('pila_ref','first'),
   puntos=('punto','size'),alta=('sev',lambda s:int((s=='Alta').sum())),ids=('punto',lambda s:', '.join(s[:6])+(' …' if len(s)>6 else '')),
   empresas=('empresa1',lambda s:', '.join(sorted(set(s)|set(p.loc[s.index,'empresa2'])))),
   prof=('prof_aprox_m',lambda s:round(float(s[(s>0)&(s<8)].median()),2) if ((s>0)&(s<8)).any() else None),x=('x','mean'),y=('y','mean')).reset_index()
z['prioridad']=np.where(z.alta>0,'1 – Alta','2 – Media/Baja'); z=z.sort_values(['UE','am'])
zc=[('Zona','zona_apique'),('UE','UE'),('Abscisa','abscisa'),('Costado','costado'),('Entre calles','entre_calles'),('Pila ref.','pila'),('Puntos','puntos'),('Alta','alta'),('Puntos incluidos','ids'),('Empresas a convocar','empresas'),('Prof. aprox. (m)','prof'),('Prioridad','prioridad'),('X','x'),('Y','y'),('Fecha apique','f'),('Resultado / cota medida','res'),('Registro fotográfico','foto')]
z['f']=z['res']=z['foto']=''
r=header(ws,'PLAN DE APIQUES Y VERIFICACIÓN DE CAMPO','Puntos con red existente o sin estado agrupados a ≤ 8 m · responde al numeral 2 del oficio CCT-ENV-COR-2026-1130',len(zc))
hrow(ws,r,[a for a,_ in zc],IND,36); r0=r+1
for i,(_,x) in enumerate(z.iterrows()):
    for j,(_,k) in enumerate(zc,1):
        v=x[k]; v=round(v,2) if isinstance(v,float) else v
        c=ws.cell(r0+i,j,None if (isinstance(v,float) and np.isnan(v)) else v); c.font=fnt(8); c.border=BR; c.alignment=CEN if k not in('ids','empresas','entre_calles') else LEFT
        if k=='prioridad': c.fill=fill('F8CBAD' if v.startswith('1') else 'FFF2CC')
        if k in('f','res','foto'): c.fill=fill('FFFDE7')
for j,w in enumerate([9,8,9,10,18,8,7,6,32,32,9,12,11,11,11,18,16],1): ws.column_dimensions[L(j)].width=w
ws.freeze_panes=ws.cell(r0,3); ws.auto_filter.ref=f'A{r}:{L(len(zc))}{r0+len(z)-1}'; page(ws,f'{r}:{r}')
# ================= HALLAZGOS =================
ws=wb.create_sheet('HALLAZGOS MODELOS')
H_=[('Modelos 541 de Calle 72 sin parámetro Element_status','6000-541-ALC, 6210-541-ALC, 6210-541-ACU, parte de 6230-541-HID','235 puntos (UE 234/235) no concluyentes','Diligenciar Element_status','ML1'),
('Zanjas y rellenos modelados como sólidos','Modelos 541 (PLU_EXC_*, *_FILL, RELLENO_RECEBO)','3.190 choques falsos','Separar excavaciones en modelo aparte','ML1'),
('Ortografía inconsistente de parámetros','"Rebuild 100%" vs "Rebuild100%"; "Interference_number" vs "Interference_Number"; "Diameter" vs "DIAMETER"','16 variantes de estado; dificulta filtros','Normalizar según BEP/EIR','ML1'),
('Cobertura parcial de redes TEL','6240-541-TEL-0001/2/3 (solo Calle 72)','TEL sin analizar en UE 233 y 236–243','Entregar modelos TEL del WF6 completo','ML1'),
('Cobertura parcial de pavimento/urbanismo','PAV 2120 / URP 2220 (solo IE16)','Recubrimiento solo verificable en UE 234–238','Entregar modelos de vías y EP completos','ML1'),
('Ductos ELM modelados como armazón estructural','6200-916-ELM-0001 (DRU_SFR_CONDUIT)','Categoría incorrecta','Corregir categoría','ML1'),
('Gas mayormente "Existente sin acción definida"','6230-916-GAS','87 % del gas sin acción (mantener/retirar/trasladar)','Definir acción con Vanti','ML1 / Vanti'),
('Vínculos anidados y circulares; 0000-217 con error al abrir subproyectos','1100-215 ↔ 1150-215; 0000-217-EST','Riesgo de duplicidad de versiones','Depurar vínculos','ML1'),
('Modelos 1100-315/316 en el NWD oficial pero no en la carpeta ACC','NWD V52','Trazabilidad de versiones','Publicar en ACC','ML1')]
r=header(ws,'HALLAZGOS DE CALIDAD DE LOS MODELOS BIM RECIBIDOS','Condicionan la confiabilidad del análisis; se solicitan a ML1 para la siguiente versión',6)
hrow(ws,r,['N.º','Hallazgo','Modelo(s)','Impacto en el análisis','Acción solicitada','Responsable'],IND,30)
for i,x in enumerate(H_):
    for j,v in enumerate((i+1,)+x,1): c=ws.cell(r+1+i,j,v); c.font=fnt(9); c.border=BR; c.alignment=TOPL
    ws.row_dimensions[r+1+i].height=32
for j,w in enumerate([5,42,42,36,32,12],1): ws.column_dimensions[L(j)].width=w
page(ws)
# ================= METODOLOGÍA =================
ws=wb.create_sheet('METODOLOGÍA')
M=[('Modelo federado','NWD oficial ML1 V52 (24-nov-2026) + 12 NWC oficiales del ACC no incluidos en el NWD (gas, hidrosanitario, TEL 0001-0003, energía, alumbrado, alcantarillado y acueducto Calle 72, estructura). Navisworks Manage 2026.'),
('Conjuntos','Por red (ALC, ACU, ELM, ALP, TEL por operador, GAS) y por estado según Element_status: existente-mantener, proyectada, intervenida, sin estado. Los elementos a retirar no se prueban.'),
('Pruebas','22 pruebas: húmedas (EAAB) vs secas (Enel, ETB, Movistar, Tigo, Vanti, Alumbrado); redes vs pavimento; redes vs urbanismo. Estático conservador, tolerancia 0,005 m. Gas con espacio libre 0,30 m (NTC 3728; EPLMB-EML-E6-RGA-0001).'),
('Depuración','Se descartan zanjas/rellenos modelados como sólidos y elementos que por diseño llegan a superficie (cámaras, postes, luminarias).'),
('Agrupación y severidad','Choques a ≤ 1 m de una misma prueba = un punto. Severidad: penetración ≥ 0,10 m alta, ≥ 0,02 m media; gas: separación < 0,10 m alta, < 0,20 m media.'),
('Origen del conflicto','Según el estado de los dos elementos: diseño vs diseño; proyectada/intervenida vs existente que permanece; condición existente; red vs superficie; no concluyente.'),
('Georreferenciación','Plano base WF6: polígonos oficiales de UE, eje abscisado cada 25 m, pilas del viaducto (Axis Pier Plan) y nomenclatura vial. Validado: bordes de UE ±6 m frente a la tabla BRT/Mixtos.'),
('Perfiles','Cota del punto vs abscisa por UE, con superficie aproximada del modelo de vías/EP. Responde al numeral 1 del oficio CCT-ENV-COR-2026-1130.'),
('Imágenes','Una vista 3D por punto (choque de mayor penetración), exportada desde Clash Detective con resaltado por elemento y atenuación del entorno.'),
('Verificación de informes previos','Los 107 registros de sep-2026 se ubicaron por pila y se contrastaron con el modelo; 107/107 confirmados.'),
('Alternativas preliminares','Criterio de jerarquía: alcantarillado por gravedad > acueducto > gas > energía > alumbrado > telecomunicaciones (se ajusta la red de menor jerarquía); gas: separación 0,30 m o protección mecánica concertada con Vanti.'),
('Limitaciones','Los modelos no reemplazan el levantamiento de campo: las cotas de redes existentes deben confirmarse con apiques, inspección de cámaras y carteras topográficas.')]
r=header(ws,'METODOLOGÍA DE COORDINACIÓN BIM','Proceso, criterios y limitaciones',4)
hrow(ws,r,['Etapa','Descripción'],IND,24)
for i,(a,b) in enumerate(M):
    c=ws.cell(r+1+i,1,a); c.font=fnt(9,True,IND); c.border=BR; c.alignment=TOPL
    ws.merge_cells(start_row=r+1+i,start_column=2,end_row=r+1+i,end_column=4); c=ws.cell(r+1+i,2,b); c.font=fnt(9); c.alignment=TOPL; c.border=BR; ws.row_dimensions[r+1+i].height=40
ws.column_dimensions['A'].width=24; ws.column_dimensions['B'].width=60; ws.column_dimensions['C'].width=40; ws.column_dimensions['D'].width=30
page(ws,landscape=False)
wb.save('out/Matriz_BIM_Interferencias_WF6_V02.xlsx'); print('ok')
