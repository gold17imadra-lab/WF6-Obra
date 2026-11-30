import pandas as pd,numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.utils import get_column_letter
from openpyxl.drawing.image import Image as XImg
from openpyxl.worksheet.table import Table,TableStyleInfo
p=pd.read_pickle('puntos.pkl'); t=pd.read_pickle('termo_cruce.pkl'); ue=pd.read_csv('UE_BRT_MIXTOS_WF6.csv').set_index('UE_MIXTOS')
d=pd.read_pickle('clashes_v02_ue.pkl')
F='Arial'; NAVY='1F3864'; H=PatternFill('solid',fgColor=NAVY); HF=Font(name=F,bold=True,color='FFFFFF',size=9)
B=Font(name=F,size=9); T=Font(name=F,bold=True,size=14,color=NAVY); S=Font(name=F,italic=True,size=9,color='595959')
thin=Side(style='thin',color='BFBFBF'); BR=Border(left=thin,right=thin,top=thin,bottom=thin)
SEV={'Alta':'F8CBAD','Media':'FFE699','Baja':'C6E0B4'}
OFICIO={235,240,242}
cols=[('ID punto','punto'),('UE (BRT/Mixtos)','UE_txt'),('Tramo','tramo'),('Abscisa','abscisa'),('Costado','costado'),('Entre calles','entre_calles'),('Calle más cercana','calle_cercana'),('Pila ref.','pila_ref'),
('Prueba','test'),('Categoría de cruce','categoria_cruce'),('Red 1','red1'),('Empresa 1','empresa1'),('Estado 1 (Element_status)','estado1'),('Elemento 1','elemento1'),('Código 1','codigo1'),('Ø 1 (m)','diam1'),('Material 1','mat1'),
('Red 2','red2'),('Empresa 2','empresa2'),('Estado 2 (Element_status)','estado2'),('Elemento 2','elemento2'),('Código 2','codigo2'),('Ø 2 (m)','diam2'),('Material 2','mat2'),
('Clasificación','clasificacion'),('Origen del conflicto','origen'),('Severidad','sev'),('Distancia mín. (m) (−=penetración)','dist_min'),('N.º choques agrupados','n_choques'),
('Cota punto (msnm)','z'),('Prof. aprox. (m)','prof_txt'),('X','x'),('Y','y'),('Interf. AT13 (1)','interf1'),('Interf. AT13 (2)','interf2'),
('Reportado por Termotécnica (sep-2026)','rep'),('Zona de apique','zona_apique'),('Apique recomendado','apique_recomendado'),('Alternativa preliminar de solución','alternativa_preliminar'),('Responsable sugerido','responsable_sugerido'),
('Choque representativo (Navisworks)','choque_rep'),('GUID','guid_rep'),('Imagen','img')]
p['rep']=np.where(p.reportado_termo,'Sí (tramo reportado)','No reportado')
p['img']='Pendiente: exportación de imágenes Navisworks'
p['tramo']=p.UE.map(ue.Descripcion)
p=p.sort_values(['UE','abscisa_m'])
wb=Workbook(); ws=wb.active; ws.title='Resumen'
def hdr(ws,row,names,widths=None):
    for j,n in enumerate(names,1):
        c=ws.cell(row,j,n); c.font=HF; c.fill=H; c.alignment=Alignment(wrap_text=True,vertical='center',horizontal='center'); c.border=BR
    ws.row_dimensions[row].height=36
ws['A1']='Matriz BIM de interferencias de redes – WF6 Metro Línea 1 (Av. Caracas, K18+960 – K23+016)'; ws['A1'].font=T
ws['A2']='Termotécnica Coindustrial S.A.S. · Residencia BIM (Ascend Group) · Fuente: federado WF6_FED_COORD_V01.nwf (NWD ML1 V52 + 12 NWC ACC), Clash Detective 25-nov-2026 · Corte 26-nov-2026'; ws['A2'].font=S
names=['UE','Tramo','Abscisa inicio','Abscisa fin','En oficio CCT-1130','Puntos reales','Choques reales','Sev. alta (puntos)','Sev. media','Sev. baja',
'Diseño vs diseño','Proyectada/intervenida vs existente','Condición existente','Red vs superficie','No concluyente','Zonas de apique','Registros Termotécnica (sep-2026)','Puntos en tramos reportados','Puntos alta NO reportados']
hdr(ws,4,names)
R=d[d.clasificacion.str.startswith('Real')]
r0=5
for i,(u,rr) in enumerate(ue.iterrows()):
    q=p[p.UE==u]; o=q.origen
    vals=[f'{rr.UE_BRT}/{u}',rr.Descripcion,rr.Abscisa_inicio,rr.Abscisa_fin,'Sí' if u in OFICIO else '',len(q),int((R.UE==u).sum()),
      int((q.sev=='Alta').sum()),int((q.sev=='Media').sum()),int((q.sev=='Baja').sum()),
      int(o.str.startswith('Diseño vs diseño').sum()),int(o.str.startswith('Diseño vs existente').sum()),int(o.str.startswith('Condición').sum()),
      int((o.str.startswith('Red existente que permanece')|o.str.startswith('Diseño: ')).sum()),int(o.str.startswith('No concluyente').sum()),
      q.zona_apique.replace('',np.nan).nunique(),int((t.UE==u).sum()),int(q.reportado_termo.sum()),int(((~q.reportado_termo)&(q.sev=='Alta')).sum())]
    for j,v in enumerate(vals,1):
        c=ws.cell(r0+i,j,v); c.font=Font(name=F,size=9,bold=(u in OFICIO)); c.border=BR
        if u in OFICIO: c.fill=PatternFill('solid',fgColor='DDEBF7')
tr=r0+len(ue)
ws.cell(tr,1,'TOTAL').font=Font(name=F,bold=True,size=9)
for j in range(6,20):
    L=get_column_letter(j); c=ws.cell(tr,j,f'=SUM({L}{r0}:{L}{tr-1})'); c.font=Font(name=F,bold=True,size=9); c.border=BR
for j,w in enumerate([10,34,11,11,10]+[11]*14,1): ws.column_dimensions[get_column_letter(j)].width=w
n=tr+2
notes=['Notas de lectura:',
'• Punto de interferencia = agrupación de choques de una misma prueba a ≤1 m (un banco de ductos genera varios choques en un mismo cruce).',
'• Choques reales = interferencia física entre redes, separación a gas <0,30 m (NTC 3728), contacto con gas y recubrimiento insuficiente bajo vía/andén. Se excluyen 11.564 choques esperados (cámaras/postes que llegan a superficie), 3.190 de zanjas/rellenos modelados como sólidos y 49 por revisar.',
'• Estado existente/proyectado tomado del parámetro Element_status-Estado_del_elemento de cada elemento (no del nombre). Elementos "Remove/Retirar" excluidos de las pruebas.',
'• UE asignada por polígono oficial (PLano_Base.dxf, bloque UE_WF6); abscisa por proyección sobre el eje abscisado del plano; calles por nomenclatura vial PAV-TI-0027.',
'• Limitación de cobertura: los modelos TEL (ETB/Movistar/Tigo) cubren solo UE 234–235 y el modelo de pavimento UE 234–238. Ausencia de choques en otras UE ≠ ausencia de interferencia.',
'• Profundidad aproximada = cota de superficie estimada del modelo de vías/EP − cota del punto; referencial, debe confirmarse con apique/topografía.',
'• "Alternativa preliminar" es una orientación técnica de coordinación BIM; no reemplaza el ajuste de diseño ni la no objeción de las empresas de servicios.']
for k,s in enumerate(notes): c=ws.cell(n+k,1,s); c.font=Font(name=F,size=9,bold=(k==0))
ws.freeze_panes='C5'
# hojas por UE
def write_points(ws,q,start):
    hdr(ws,start,[c[0] for c in cols])
    for i,(_,r) in enumerate(q.iterrows()):
        for j,(_,k) in enumerate(cols,1):
            v=r[k]
            if isinstance(v,float) and np.isnan(v): v=None
            if k in('x','y','z','dist_min','diam1','diam2') and v is not None: v=round(float(v),3)
            c=ws.cell(start+1+i,j,v); c.font=B; c.border=BR
            if k=='sev' and v in SEV: c.fill=PatternFill('solid',fgColor=SEV[v])
    widths={'punto':14,'tramo':22,'entre_calles':18,'categoria_cruce':22,'elemento1':26,'elemento2':26,'codigo1':22,'codigo2':22,'clasificacion':30,'origen':38,'alternativa_preliminar':70,'responsable_sugerido':28,'guid_rep':34,'img':26,'rep':16,'estado1':20,'estado2':20}
    for j,(_,k) in enumerate(cols,1): ws.column_dimensions[get_column_letter(j)].width=widths.get(k,12)
    end=start+len(q)
    tab=Table(displayName=f'T_{ws.title.replace(" ","_")}',ref=f'A{start}:{get_column_letter(len(cols))}{end}')
    tab.tableStyleInfo=TableStyleInfo(name='TableStyleLight1',showRowStripes=True); ws.add_table(tab)
    ws.freeze_panes=ws.cell(start+1,3)
for u,rr in ue.iterrows():
    ws=wb.create_sheet(f'UE_{rr.UE_BRT}-{u}'); q=p[p.UE==u]
    ws['A1']=f'UE {rr.UE_BRT}/{u} – {rr.Descripcion} – {rr.Abscisa_inicio} a {rr.Abscisa_fin}'+('  ·  UE DEL OFICIO CCT-ENV-COR-2026-1130' if u in OFICIO else ''); ws['A1'].font=Font(name=F,bold=True,size=13,color=NAVY)
    ws['A2']=f'{len(q)} puntos reales · {int((q.sev=="Alta").sum())} de severidad alta · {q.zona_apique.replace("",np.nan).nunique()} zonas de apique · {int((t.UE==u).sum())} registros de Termotécnica (sep-2026)'; ws['A2'].font=S
    img=XImg(f'out/perfiles/Perfil_UE{u}.png'); img.width=1500; img.height=520; ws.add_image(img,'A3')
    write_points(ws,q,30)
ws=wb.create_sheet('Todos_los_puntos'); ws['A1']='Todos los puntos reales (4.280)'; ws['A1'].font=T; write_points(ws,p,3)
# cruce termo
ws=wb.create_sheet('Cruce_Termotecnica')
ws['A1']='Verificación BIM de los registros remitidos por Termotécnica (CS-0000069, 15-sep-2026 y CS-0000071, 23-sep-2026)'; ws['A1'].font=T
ws['A2']='Cada registro se ubicó por sus pilas (coordenadas del plano base) y se contrastó con los puntos del modelo 3D en el mismo tramo (±15 m).'; ws['A2'].font=S
tc=[('UE','UE'),('Archivo fuente','archivo'),('Pila(s)','pila_txt'),('Abscisa reportada','abscisa_txt'),('Abscisa real por pila (K)','abs_k'),('Diferencia (m)','dif_abs_m'),('Redes reportadas','redes'),('Descripción reportada','descripcion'),('Nivel reportado','nivel'),
('Verificación BIM','verificacion_BIM'),('Puntos del modelo en el tramo','n_puntos_modelo'),('De ellos, severidad alta','n_alta_modelo'),('Empresas involucradas (modelo)','empresas_modelo'),('Observación','obs')]
t['abs_k']=t.abs_pila_m.map(lambda m:f'K{int(m//1000)}+{int(round(m%1000))%1000:03d}' if m==m else '')
def obs(r):
    o=[]
    if r.dif_abs_m==r.dif_abs_m and abs(r.dif_abs_m)>50: o.append(f'Abscisa reportada desfasada {abs(r.dif_abs_m):.0f} m respecto a la pila')
    if r.nivel=='SIN ASIGNAR': o.append('Sin nivel de atención en la fuente; el modelo permite calificarlo')
    if r.n_alta_modelo>0 and r.nivel in('BAJA','MEDIA'): o.append('Nivel reportado inferior a lo que muestra el modelo')
    return '; '.join(o)
t['obs']=t.apply(obs,axis=1)
hdr(ws,4,[c[0] for c in tc])
for i,(_,r) in enumerate(t.sort_values(['UE']).iterrows()):
    for j,(_,k) in enumerate(tc,1):
        v=r[k]; v=None if isinstance(v,float) and np.isnan(v) else (round(v) if isinstance(v,float) else v)
        c=ws.cell(5+i,j,v); c.font=B; c.border=BR; c.alignment=Alignment(wrap_text=k in('redes','descripcion','empresas_modelo','obs'),vertical='top')
for j,w in enumerate([6,26,16,14,12,10,40,60,10,22,10,10,40,45],1): ws.column_dimensions[get_column_letter(j)].width=w
ws.freeze_panes='D5'
# zonas apique
ws=wb.create_sheet('Zonas_apique'); ws['A1']='Zonas de apique priorizadas (puntos con red existente agrupados a ≤8 m)'; ws['A1'].font=T
z=p[p.zona_apique!=''].groupby('zona_apique').agg(UE=('UE_txt','first'),abscisa=('abscisa','first'),costado=('costado','first'),entre_calles=('entre_calles','first'),pila=('pila_ref','first'),
   puntos=('punto','size'),alta=('sev',lambda s:int((s=='Alta').sum())),empresas=('empresa1',lambda s:', '.join(sorted(set(s)|set(p.loc[s.index,'empresa2'])))),
   prof=('prof_aprox_m',lambda s:round(float(s[(s>0)&(s<8)].median()),2) if ((s>0)&(s<8)).any() else None),x=('x','mean'),y=('y','mean'))
z['prioridad']=np.where(z.alta>0,'1 – Alta','2 – Media/Baja'); z=z.reset_index().sort_values(['prioridad','UE','abscisa'])
zc=['zona_apique','UE','abscisa','costado','entre_calles','pila','puntos','alta','empresas','prof','prioridad','x','y']
hdr(ws,3,['Zona','UE','Abscisa','Costado','Entre calles','Pila ref.','Puntos','Alta','Empresas','Prof. aprox. mediana (m)','Prioridad','X','Y'])
for i,(_,r) in enumerate(z.iterrows()):
    for j,k in enumerate(zc,1):
        v=r[k]; v=round(v,2) if isinstance(v,float) else v
        c=ws.cell(4+i,j,v); c.font=B; c.border=BR
for j,w in enumerate([10,10,11,11,20,10,8,8,45,12,14,12,12],1): ws.column_dimensions[get_column_letter(j)].width=w
ws.freeze_panes='B4'
# hallazgos de calidad
ws=wb.create_sheet('Hallazgos_modelos'); ws['A1']='Hallazgos de calidad de los modelos BIM recibidos (afectan la confiabilidad del análisis)'; ws['A1'].font=T
H_=[('Modelos 541 de Calle 72 sin parámetro Element_status','6000-541-ALC, 6210-541-ALC, 6210-541-ACU, parte de 6230-541-HID','680 choques reales "No concluyentes" en UE 234/235','Solicitar a ML1 diligenciar Element_status'),
('Zanjas y rellenos modelados como sólidos','Modelos 541 (PLU_EXC_*, *_FILL, RELLENO_RECEBO)','3.190 choques falsos descartados','Separar excavaciones en modelo aparte o fase de demolición'),
('Ortografía inconsistente de parámetros','"Rebuild 100%" vs "Rebuild100%"; "Interference_number" vs "Interference_Number"; "Diameter" vs "DIAMETER"','16 variantes de estado; dificulta filtros automáticos','Normalizar según BEP/EIR'),
('Cobertura parcial de redes TEL','6240-541-TEL-0001/2/3 solo Calle 72','TEL ausente en UE 233 y 236–243','Solicitar modelos TEL completos del WF6'),
('Cobertura parcial de pavimento/urbanismo','PAV 2120 / URP 2220 solo IE16','Prueba de recubrimiento solo en UE 234–238','Solicitar modelos de vías y EP del tramo completo'),
('Ductos ELM modelados como armazón estructural','6200-916-ELM-0001 (DRU_SFR_CONDUIT)','Categoría incorrecta; afecta conjuntos de búsqueda','Corregir categoría'),
('Red de gas mayormente "Existente sin acción definida"','6230-916-GAS','87 % del gas sin acción definida (mantener/retirar/trasladar)','Vanti/ML1 deben definir acción'),
('Vínculos anidados y circulares; modelo 0000-217 con error al abrir subproyectos','1100-215 ↔ 1150-215; 0000-217-EST','Riesgo de duplicidad/versiones','Depurar vínculos'),
('Modelos 1100-315/316 en el NWD oficial pero no en la carpeta ACC','NWD V52','Trazabilidad de versiones','Publicar en ACC')]
hdr(ws,3,['Hallazgo','Modelo(s)','Impacto en el análisis','Acción solicitada'])
for i,r in enumerate(H_):
    for j,v in enumerate(r,1): c=ws.cell(4+i,j,v); c.font=B; c.border=BR; c.alignment=Alignment(wrap_text=True,vertical='top')
for j,w in enumerate([45,45,45,40],1): ws.column_dimensions[get_column_letter(j)].width=w
# metodologia
ws=wb.create_sheet('Metodologia'); ws['A1']='Metodología'; ws['A1'].font=T
M=['1. Federado: NWD oficial ML1 V52 (24-nov-2026) + 12 NWC oficiales del ACC no incluidos en el NWD (GAS, HID, TEL 0001-0003, ELM, ALP, ALC, ACU Calle 72, EST).',
'2. Conjuntos por red y estado (Element_status): Existente-mantener, Proyectada, Intervenida en sitio, Sin estado; los elementos a retirar no se prueban.',
'3. Matriz de 22 pruebas red vs red (húmedas EAAB vs secas Enel/TEL por operador/Vanti/ALP) + redes vs pavimento + redes vs urbanismo. Estático conservador, tolerancia 0,005 m; gas con espacio libre 0,30 m (NTC 3728, EPLMB-EML-E6-RGA-0001).',
'4. Depuración: se descartan zanjas/rellenos modelados como sólidos y elementos que por diseño llegan a superficie (cámaras, postes, luminarias).',
'5. Agrupación de choques a ≤1 m por prueba en puntos de interferencia; severidad por penetración (≥0,10 m alta; ≥0,02 m media) o separación a gas (<0,10 m alta; <0,20 m media).',
'6. Origen del conflicto según estado de los dos elementos: diseño vs diseño; proyectada/intervenida vs existente que permanece; condición existente; red vs superficie; no concluyente.',
'7. Georreferenciación con PLano_Base.dxf: polígonos oficiales de UE, eje abscisado cada 25 m, pilas del viaducto (Axis Pier Plan) y nomenclatura vial.',
'8. Perfiles longitudinales: cota del punto vs abscisa con la superficie aproximada del modelo de vías/EP.',
'9. Verificación de los 107 registros remitidos por Termotécnica en sep-2026, ubicándolos por pila.',
'10. Alternativas preliminares por tipo de conflicto con criterio de jerarquía (alcantarillado por gravedad > acueducto > gas > energía > alumbrado > telecomunicaciones).']
for i,s in enumerate(M): c=ws.cell(3+i,1,s); c.font=Font(name=F,size=10); c.alignment=Alignment(wrap_text=True)
ws.column_dimensions['A'].width=150
wb.save('out/Matriz_BIM_Interferencias_WF6_V02.xlsx'); print('saved')
