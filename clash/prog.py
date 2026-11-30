import pandas as pd,json,datetime as dt
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.drawing.image import Image as XImg
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter as L
FN='Artifakt Element Light'; NAVY='1F3864'
sd=Side(style='thin',color='BFBFBF'); BR=Border(left=sd,right=sd,top=sd,bottom=sd)
d0=dt.date(2026,11,30)
DIAS=['Lunes','Martes','Miércoles','Jueves','Viernes','Sábado']
# actividades de EJEMPLO para el piloto
EX=[(0,235,21720,21800,'Occidental','Calle 69 – Calle 70','Redes húmedas','Excavación y tendido de red de alcantarillado combinado','Cuadrilla redes 1','Residente de redes húmedas'),
(0,240,20560,20620,'Oriental','Calle 58 – Calle 59','Redes secas','Canalización de ductos Enel MT','Cuadrilla redes secas 1','Residente de redes secas'),
(0,242,19700,19760,'Occidental','Calle 51','Urbanismo','Demolición de andén existente','Cuadrilla urbanismo 1','Residente de urbanismo'),
(1,235,21800,21880,'Occidental','Calle 70 – Calle 70A','Redes húmedas','Excavación y tendido de red de alcantarillado combinado','Cuadrilla redes 1','Residente de redes húmedas'),
(1,234,22240,22320,'Oriental','Calle 72A – Calle 73','Redes secas','Canalización de telecomunicaciones (ETB/Tigo)','Cuadrilla redes secas 2','Residente de redes secas'),
(1,237,21300,21360,'Occidental','Calle 64B – Calle 65','Pavimentos','Fresado y retiro de carpeta asfáltica','Cuadrilla pavimentos 1','Residente de pavimentos'),
(2,235,21880,21960,'Oriental','Calle 70A – Calle 71','Redes húmedas','Instalación de acometidas de acueducto','Cuadrilla redes 2','Residente de redes húmedas'),
(2,240,20620,20700,'Oriental','Calle 59 – Calle 60','Redes secas','Canalización de ductos Enel MT','Cuadrilla redes secas 1','Residente de redes secas'),
(2,236,21560,21640,'Occidental','Calle 67 – Calle 68','Urbanismo','Construcción de andén en concreto','Cuadrilla urbanismo 1','Residente de urbanismo'),
(3,242,19600,19680,'Oriental','Calle 50','Redes húmedas','Construcción de pozo de inspección y tendido de alcantarillado','Cuadrilla redes 1','Residente de redes húmedas'),
(3,239,20800,20880,'Occidental','Calle 61 – Calle 61A','Redes secas','Instalación de cámaras de energía','Cuadrilla redes secas 2','Residente de redes secas'),
(3,238,21040,21120,'Oriental','Calle 63 – Calle 64','Pavimentos','Conformación de subrasante y base granular','Cuadrilla pavimentos 1','Residente de pavimentos'),
(4,241,20100,20180,'Occidental','Calle 54 – Calle 55','Redes húmedas','Excavación y tendido de red de alcantarillado combinado','Cuadrilla redes 2','Residente de redes húmedas'),
(4,243,19280,19360,'Oriental','Calle 47','Redes secas','Traslado de red de gas (con Vanti)','Cuadrilla redes secas 1','Residente de redes secas'),
(4,233,22700,22780,'Occidental','Calle 76 – Calle 77','Urbanismo','Instalación de mobiliario urbano','Cuadrilla urbanismo 2','Residente de urbanismo'),
(5,235,22000,22080,'Occidental','Calle 71 – Calle 71A','Pavimentos','Fundida de losa de concreto hidráulico','Cuadrilla pavimentos 1','Residente de pavimentos'),
(5,234,22400,22480,'Occidental','Calle 74 – Calle 75','Redes húmedas','Apiques de verificación (zonas AP)','Cuadrilla apiques','Residente de redes húmedas')]
HR=[('07:00','12:00'),('07:00','16:00'),('08:00','11:00'),('07:00','15:00'),('09:00','17:00'),('07:00','10:00'),('07:00','12:00'),('08:00','16:00'),('13:00','17:00'),('07:00','14:00'),('09:00','13:00'),('07:00','11:00'),('07:00','15:00'),('08:00','12:00'),('13:00','17:00'),('07:00','13:00'),('07:00','10:00')]
def k(m): return f'K{m//1000}+{m%1000:03d}'
rows=[]
for (di,u,a,b,cos,ref,esp,act,cua,res),(hi,hf) in zip(EX,HR):
    f=d0+dt.timedelta(days=di)
    rows.append(dict(fecha=f.isoformat(),dia=DIAS[di],hi=hi,hf=hf,ue=u,ini=a,fin=b,costado=cos,ref=ref,esp=esp,act=act,cuadrilla=cua,resp=res,estado='Programada',obs='EJEMPLO – reemplazar con la programación real'))
json.dump({'semana':f'{d0.isoformat()}','titulo':'Semana del 30 de noviembre al 5 de diciembre de 2026','ejemplo':True,'acts':rows},open('/home/claude/dash/site/data/programacion.json','w'),ensure_ascii=False,indent=0)
# plantilla Excel
wb=Workbook(); ws=wb.active; ws.title='Programación semanal'; ws.sheet_view.showGridLines=False
ws['A1']='Programación semanal de obra – WF6 (insumo del dashboard de interferencias)'; ws['A1'].font=Font(name=FN,size=13,bold=True,color=NAVY)
ws['A2']='Una fila por actividad y día. Horas en formato 24 h (07:00). Abscisas en metros (ej. 21720 = K21+720). Columnas obligatorias marcadas con *. Enviar a la residencia BIM cada domingo/lunes antes de las 6:00 a. m.'; ws['A2'].font=Font(name=FN,size=9,color='595959')
lg=XImg('/home/claude/brand/image1.png'); lg.width=171; lg.height=45; ws.add_image(lg,'L1')
H=['Fecha *','Día','Hora inicio','Hora fin','UE (Mixtos) *','Abscisa inicio (m) *','Abscisa fin (m) *','Costado *','Calle / referencia','Especialidad *','Actividad *','Frente / cuadrilla','Responsable (residente) *','Estado','Observaciones']
W=[12,11,9,9,10,12,12,11,22,15,44,20,26,13,40]
for j,(h,w) in enumerate(zip(H,W),1):
    c=ws.cell(4,j,h); c.font=Font(name=FN,size=9,bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor=NAVY); c.alignment=Alignment(horizontal='center',vertical='center',wrap_text=True); c.border=BR
    ws.column_dimensions[L(j)].width=w
ws.row_dimensions[4].height=45
for i,r in enumerate(rows,5):
    vals=[dt.date.fromisoformat(r['fecha']),r['dia'],r['hi'],r['hf'],r['ue'],r['ini'],r['fin'],r['costado'],r['ref'],r['esp'],r['act'],r['cuadrilla'],r['resp'],r['estado'],r['obs']]
    for j,v in enumerate(vals,1):
        c=ws.cell(i,j,v); c.font=Font(name=FN,size=9); c.border=BR; c.alignment=Alignment(horizontal='left' if j in(9,11,12,13,15) else 'center',vertical='center',wrap_text=True)
        if j==1: c.number_format='dd/mm/yyyy'
    ws.row_dimensions[i].height=15
last=4+len(rows)+60
for i in range(5+len(rows),last+1):
    for j in range(1,16): ws.cell(i,j).border=BR; ws.cell(i,j).font=Font(name=FN,size=9)
    ws.cell(i,1).number_format='dd/mm/yyyy'
for col,lst in [('H','"Occidental,Oriental,Ambos,Separador central"'),('J','"Redes húmedas,Redes secas,Urbanismo,Pavimentos"'),('N','"Programada,En ejecución,Ejecutada,Suspendida"'),('E','"233,234,235,236,237,238,239,240,241,242,243"')]:
    dv=DataValidation(type='list',formula1=lst,allow_blank=True); dv.add(f'{col}5:{col}{last}'); ws.add_data_validation(dv)
ws.auto_filter.ref=f'A4:O{last}'; ws.freeze_panes='A5'
wb.save('/mnt/user-data/outputs/Plantilla_Programacion_Semanal_WF6.xlsx'); print('ok',len(rows))
