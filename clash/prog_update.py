# Uso: python3 prog_update.py Programacion.xlsx "Semana del ... al ..."  -> actualiza data/programacion.json
import sys,json,datetime as dt,openpyxl
DIAS=['Lunes','Martes','Miércoles','Jueves','Viernes','Sábado','Domingo']
wb=openpyxl.load_workbook(sys.argv[1],data_only=True); ws=wb.worksheets[0]
acts=[]
for r in ws.iter_rows(min_row=5,values_only=True):
    if not r[0] or not r[4]: continue
    hh=lambda v,d: (v.strftime('%H:%M') if hasattr(v,'strftime') else (str(v)[:5] if v else d))
    f=r[0] if isinstance(r[0],(dt.date,dt.datetime)) else dt.datetime.strptime(str(r[0])[:10],'%d/%m/%Y')
    f=f.date() if isinstance(f,dt.datetime) else f
    acts.append(dict(fecha=f.isoformat(),dia=DIAS[f.weekday()],hi=hh(r[2],'07:00'),hf=hh(r[3],'17:00'),ue=int(r[4]),ini=float(r[5]),fin=float(r[6]),costado=r[7] or 'Ambos',ref=r[8] or '',esp=r[9] or '',act=r[10] or '',cuadrilla=r[11] or '',resp=r[12] or '',estado=r[13] or 'Programada',obs=r[14] or ''))
json.dump({'titulo':sys.argv[2] if len(sys.argv)>2 else '','ejemplo':False,'acts':acts},open('/home/claude/dash/site/data/programacion.json','w'),ensure_ascii=False)
print(len(acts),'actividades')
