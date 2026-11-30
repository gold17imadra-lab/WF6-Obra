# Matriz BIM WF6 COORD V02 (análisis para la demanda) — hojas por UE con foto por punto.
# Uso: python demanda_excel.py <dir_proc> <dir_imagenes> <salida.xlsx> <ruta_relativa_imagenes_desde_xlsx>
import sys, os, io, numpy as np, pandas as pd
from PIL import Image
from openpyxl import Workbook
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

PROC, IMGDIR, OUT, RELIMG = sys.argv[1:5]
pts = pd.read_pickle(os.path.join(PROC, 'demanda_puntos.pkl'))
ch = pd.read_pickle(os.path.join(PROC, 'demanda_choques.pkl'))
ue = pd.read_csv(os.path.join(PROC, 'UE_BRT_MIXTOS_WF6.csv')).sort_values('UE_BRT')

NAVY, ACC = '1F3864', '2747C9'
HDR = PatternFill('solid', fgColor=NAVY); HF = Font(bold=True, color='FFFFFF', name='Calibri', size=10)
SEVF = {'Alta': PatternFill('solid', fgColor='F4CCCC'), 'Media': PatternFill('solid', fgColor='FCE4D6'),
        'Baja': PatternFill('solid', fgColor='E2EFDA')}
SEVT = {'Alta': Font(bold=True, color='9C0006'), 'Media': Font(bold=True, color='9C5700'), 'Baja': Font(bold=True, color='375623')}
thin = Side(style='thin', color='D9E1F0'); BRD = Border(left=thin, right=thin, top=thin, bottom=thin)
WR = Alignment(wrap_text=True, vertical='top'); CT = Alignment(horizontal='center', vertical='center', wrap_text=True)
GRUPO_TXT = {'EXI_vs_PRO': 'Existente que permanece vs proyectada (misma red)',
             'PRO_vs_PRO': 'Proyectada vs proyectada (entre disciplinas) + separación de gas',
             'SECUENCIA': 'Secuencia constructiva: red a retirar/trasladar vs proyectada'}
HOJA = {'EXI_vs_PRO': 'EXI-PRO', 'PRO_vs_PRO': 'PRO-PRO', 'SECUENCIA': 'SECUENCIA'}

def thumb(fn, px=210):
    p = os.path.join(IMGDIR, fn)
    if not fn or not os.path.exists(p): return None
    im = Image.open(p).convert('RGB'); w, h = im.size; c = int(min(w, h) * 0.72)
    im = im.crop(((w - c) // 2, (h - c) // 2, (w + c) // 2, (h + c) // 2)).resize((px, px), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'JPEG', quality=72, optimize=True); b.seek(0); return b

def header(ws, row, cols, widths):
    for j, (c, w) in enumerate(zip(cols, widths), 1):
        x = ws.cell(row=row, column=j, value=c); x.fill = HDR; x.font = HF; x.alignment = CT; x.border = BRD
        ws.column_dimensions[get_column_letter(j)].width = w
    ws.row_dimensions[row].height = 42

def title(ws, t, sub):
    ws['A1'] = t; ws['A1'].font = Font(bold=True, size=14, color=NAVY)
    ws['A2'] = sub; ws['A2'].font = Font(italic=True, size=9, color='7B86A0')

def cm(v): return None if pd.isna(v) else round(float(v) * 100, 1)
def dm(v): return None if pd.isna(v) else round(float(v), 3)

wb = Workbook()
# ---------------- Resumen ----------------
ws = wb.active; ws.title = 'Resumen'
title(ws, 'Matriz BIM de interferencias WF6 — Federado WF6_FED_COORD_V02 (análisis para reclamo)',
      'Fuente: Clash Detective Navisworks Manage 2026, 27 pruebas red vs red, 30-nov-2026. Puntos = choques agrupados a 1 m por prueba. '
      'Los resultados del modelo no son diseño aprobado: cada punto debe confirmarse contra el plano de diseño firmado (número y revisión).')
cols = ['UE BRT', 'UE Mixtos', 'Tramo', 'Abscisas', 'En oficio CCT-1130']
for g in ['EXI_vs_PRO', 'PRO_vs_PRO', 'SECUENCIA']:
    cols += [f'{HOJA[g]} Alta', f'{HOJA[g]} Media', f'{HOJA[g]} Baja', f'{HOJA[g]} Total']
header(ws, 4, cols, [8, 9, 30, 18, 9] + [8] * 12)
r0 = 5
for i, u in enumerate(ue.itertuples(), r0):
    row = [u.UE_BRT, u.UE_MIXTOS, u.Descripcion, f'{u.Abscisa_inicio} – {u.Abscisa_fin}', u.En_oficio_CCT]
    for g in ['EXI_vs_PRO', 'PRO_vs_PRO', 'SECUENCIA']:
        s = pts[(pts.UE == u.UE_MIXTOS) & (pts.grupo == g)].severidad.value_counts()
        row += [int(s.get('Alta', 0)), int(s.get('Media', 0)), int(s.get('Baja', 0)), int(s.sum())]
    for j, v in enumerate(row, 1):
        c = ws.cell(row=i, column=j, value=v); c.border = BRD
        if j > 5 and (j - 6) % 4 == 0: c.fill = SEVF['Alta']
r1 = r0 + len(ue)
ws.cell(row=r1, column=1, value='TOTAL').font = Font(bold=True)
for j in range(6, len(cols) + 1):
    L = get_column_letter(j); c = ws.cell(row=r1, column=j, value=f'=SUM({L}{r0}:{L}{r1 - 1})'); c.font = Font(bold=True); c.border = BRD
ws.freeze_panes = 'F5'
# tabla por prueba
r = r1 + 3
ws.cell(row=r, column=1, value='Choques por prueba (depuración documentada)').font = Font(bold=True, size=12, color=NAVY)
tcols = ['Prueba', 'Grupo', 'Tipo', 'Choques Navisworks', 'Excluidos', 'Reportados', 'Puntos', 'Alta', 'Media', 'Baja']
for j, c in enumerate(tcols, 1):
    x = ws.cell(row=r + 1, column=j, value=c); x.fill = HDR; x.font = HF; x.alignment = CT
orden = sorted(ch.test.unique(), key=lambda t: (t[0] != 'D' or t.startswith('DB'), t[0] == 'S', t))
for k, t in enumerate(orden, r + 2):
    a = ch[ch.test == t]; p = pts[pts.test == t].severidad.value_counts()
    vals = [t, HOJA[a.grupo.iloc[0]], a.tipo_prueba.iloc[0], len(a), int((a.excluido != '').sum()), int((a.excluido == '').sum()),
            int(pts[pts.test == t].shape[0]), int(p.get('Alta', 0)), int(p.get('Media', 0)), int(p.get('Baja', 0))]
    for j, v in enumerate(vals, 1): ws.cell(row=k, column=j, value=v).border = BRD
for t in ['D04_GAS', 'S04_GAS', 'DB10_GAS_TEL']:
    if t not in set(ch.test):
        k += 1; ws.cell(row=k, column=1, value=t); ws.cell(row=k, column=3, value='0 choques en Navisworks')

# ---------------- Criterios ----------------
ws = wb.create_sheet('Criterios_severidad')
title(ws, 'Criterios de severidad', 'Reglas escritas y reproducibles: consecuencia del conflicto × dificultad de resolverlo sin rediseño.')
crit = [
    ('ALTA (N1 – Reclamo)', 'Choque físico con penetración ≥ 2 cm y cualquiera de: alcantarillado por gravedad · cámara/pozo/caja/válvula · contacto físico con gas · '
     'ambas redes ≥ 0,15 m (6") con penetración ≥ 5 cm. Separación de gas con contacto (distancia ≤ 0).', 'Error de diseño que exige rediseño; va al reclamo previa confirmación en plano.'),
    ('MEDIA (N2 – Reclamo con soporte)', 'Separación con red de gas entre 0 y 0,30 m (NTC 3728) · una red ≥ 6" contra otra red · acueducto con penetración ≥ 5 cm · '
     'estructura proyectada sobre estructura existente que se mantiene (verificar si es reemplazo).', 'Requiere solución técnica concertada con el operador.'),
    ('BAJA (N3 – Anexo)', 'Penetración < 2 cm (tolerancia de modelado) · ductos/tuberías flexibles < 6".', 'Resoluble en obra: se documenta, no se reclama.'),
    ('SECUENCIA – Alta', 'Red de gas, cámara/pozo/caja o posible red matriz (≥ 12") a retirar/trasladar que ocupa el espacio de la proyectada.', 'Provisional o by-pass obligado si sigue en servicio.'),
    ('SECUENCIA – Media', 'Otra red a retirar/trasladar con penetración ≥ 2 cm.', 'Provisional si sigue en servicio (verificar en campo).'),
    ('SECUENCIA – Baja', 'Penetración < 2 cm.', 'Tolerancia de modelado.'),
]
header(ws, 4, ['Nivel', 'Condición', 'Uso'], [30, 110, 50])
for i, row in enumerate(crit, 5):
    for j, v in enumerate(row, 1):
        c = ws.cell(row=i, column=j, value=v); c.alignment = WR; c.border = BRD
    ws.row_dimensions[i].height = 48
r = 5 + len(crit) + 2
ws.cell(row=r, column=1, value='Exclusiones aplicadas después de correr Navisworks (no se oculta nada: ver hoja Exclusiones)').font = Font(bold=True, color=NAVY)
for i, (k, v) in enumerate(ch[ch.excluido != ''].excluido.value_counts().items(), r + 1):
    ws.cell(row=i, column=1, value=int(v)); ws.cell(row=i, column=2, value=k).alignment = WR
r = i + 2
for i, t in enumerate([
    'Umbrales: tolerancia de modelado 2 cm · penetración relevante 5 cm · red rígida ≥ 0,15 m (6") · posible matriz ≥ 0,30 m (12", confirmar con EAAB) · separación gas 0,30 m.',
    'Jerarquía para definir qué red se mueve: ALC gravedad > ACU > gas > energía > alumbrado > telecom.',
    'Pruebas a tolerancia 0,01 m (choque) y 0,30 m (separación de gas). El filtro "resoluble en obra" se aplica después y queda documentado.',
    'Ningún punto Alta va al reclamo sin confirmarlo contra el plano de diseño firmado (número de plano y revisión). Este material no es asesoría legal.'], r):
    ws.cell(row=i, column=1, value='•'); ws.cell(row=i, column=2, value=t).alignment = WR; ws.row_dimensions[i].height = 30

# ---------------- hojas por UE ----------------
BASE = ['ID punto', 'Severidad', 'Nivel', 'Criterio', 'Prueba', 'Tipo', 'Abscisa', 'Costado', 'Calle cercana', 'Entre calles',
        'Red A', 'Operador A', 'Estado A', 'Elemento A', 'Categoría A', 'Ø A (m)', 'ID Revit A',
        'Red B', 'Operador B', 'Estado B', 'Elemento B', 'Categoría B', 'Ø B (m)', 'ID Revit B',
        'Penetración (cm)', 'Separación (cm)', 'N° choques', 'Foto', 'Imagen completa', 'Modelo A', 'Modelo B', 'Interferencia AT13',
        'X', 'Y', 'Z', 'Plano de diseño', 'Revisión', 'Confirmado en plano', 'Observaciones']
WBASE = [15, 9, 14, 34, 16, 12, 10, 11, 11, 18, 12, 11, 16, 26, 14, 7, 10, 12, 11, 14, 26, 14, 7, 10, 9, 9, 7, 30, 11, 18, 18, 12,
         11, 11, 8, 16, 9, 11, 30]
SEQ = ['¿Existe en campo?', '¿En servicio?', 'Matriz / secundaria', 'Provisional / by-pass requerido']
PX = 210
for u in ue.itertuples():
    for g in ['EXI_vs_PRO', 'PRO_vs_PRO', 'SECUENCIA']:
        sub = pts[(pts.UE == u.UE_MIXTOS) & (pts.grupo == g)].copy()
        sub['_o'] = sub.severidad.map({'Alta': 0, 'Media': 1, 'Baja': 2}); sub = sub.sort_values(['_o', 'abscisa_m'])
        ws = wb.create_sheet(f'{u.UE_BRT}-{u.UE_MIXTOS} {HOJA[g]}')
        title(ws, f'UE {u.UE_BRT}/{u.UE_MIXTOS} · {u.Descripcion} · {u.Abscisa_inicio}–{u.Abscisa_fin} — {GRUPO_TXT[g]}',
              f'{len(sub)} puntos · Alta {int((sub.severidad == "Alta").sum())} · Media {int((sub.severidad == "Media").sum())} · '
              f'Baja {int((sub.severidad == "Baja").sum())}. Foto: rojo = elemento A, verde = elemento B.')
        cols = BASE + (SEQ if g == 'SECUENCIA' else []); widths = WBASE + ([12] * 4 if g == 'SECUENCIA' else [])
        header(ws, 4, cols, widths)
        fcol = cols.index('Foto') + 1
        dv = DataValidation(type='list', formula1='"Sí,No,Pendiente"', allow_blank=True); ws.add_data_validation(dv)
        for i, p in enumerate(sub.itertuples(), 5):
            vals = [p.id_punto, p.severidad, p.nivel, p.criterio_severidad, p.test, p.tipo_prueba, p.abscisa, p.costado, p.calle_cercana, p.entre_calles,
                    p.red1, p.empresa1, p.estado1, p.elemento1, p.categoria1, dm(p.diametro_m1), p.id1,
                    p.red2, p.empresa2, p.estado2, p.elemento2, p.categoria2, dm(p.diametro_m2), p.id2,
                    cm(p.max_pen_m), cm(p.min_sep_m), int(p.n_choques), None, 'Abrir', p.modelo1, p.modelo2,
                    (p.interf_AT13_1 or p.interf_AT13_2 or None), round(p.x, 3), round(p.y, 3), round(p.z, 3), None, None, 'Pendiente', None]
            if g == 'SECUENCIA': vals += ['Pendiente', 'Pendiente', 'Por confirmar', None]
            for j, v in enumerate(vals, 1):
                c = ws.cell(row=i, column=j, value=v); c.border = BRD; c.alignment = WR
            sc = ws.cell(row=i, column=2); sc.fill = SEVF.get(p.severidad, PatternFill()); sc.font = SEVT.get(p.severidad, Font()); sc.alignment = CT
            lk = ws.cell(row=i, column=fcol + 1); lk.hyperlink = f'{RELIMG}/{p.imagen}'; lk.font = Font(color=ACC, underline='single')
            dv.add(ws.cell(row=i, column=cols.index('Confirmado en plano') + 1))
            if g == 'SECUENCIA':
                dv.add(ws.cell(row=i, column=len(BASE) + 1)); dv.add(ws.cell(row=i, column=len(BASE) + 2))
            b = thumb(p.imagen, PX)
            if b:
                im = XLImage(b); im.width = im.height = PX; ws.add_image(im, f'{get_column_letter(fcol)}{i}')
            ws.row_dimensions[i].height = PX * 0.75 + 4
        ws.freeze_panes = 'C5'
        if len(sub): ws.auto_filter.ref = f'A4:{get_column_letter(len(cols))}{4 + len(sub)}'

# ---------------- Todos los puntos (sin fotos) ----------------
ws = wb.create_sheet('Todos_los_puntos')
cols = ['ID punto', 'Grupo', 'UE BRT', 'UE Mixtos', 'Severidad', 'Criterio', 'Prueba', 'Abscisa', 'Abscisa (m)', 'Costado', 'Calle cercana',
        'Red A', 'Estado A', 'Elemento A', 'Ø A', 'Red B', 'Estado B', 'Elemento B', 'Ø B', 'Penetración (cm)', 'Separación (cm)', 'N° choques',
        'Imagen', 'X', 'Y', 'Z', 'GUIDs de choques']
header(ws, 1, cols, [15, 11, 7, 8, 9, 40, 16, 10, 10, 10, 11, 12, 18, 24, 7, 12, 18, 24, 7, 9, 9, 7, 13, 11, 11, 8, 40])
for i, p in enumerate(pts.itertuples(), 2):
    vals = [p.id_punto, HOJA[p.grupo], p.UE_BRT, p.UE, p.severidad, p.criterio_severidad, p.test, p.abscisa, round(p.abscisa_m, 1), p.costado, p.calle_cercana,
            p.red1, p.estado1, p.elemento1, dm(p.diametro_m1), p.red2, p.estado2, p.elemento2, dm(p.diametro_m2), cm(p.max_pen_m), cm(p.min_sep_m),
            int(p.n_choques), p.imagen, round(p.x, 3), round(p.y, 3), round(p.z, 3), p.guids]
    for j, v in enumerate(vals, 1): ws.cell(row=i, column=j, value=v)
    ws.cell(row=i, column=5).fill = SEVF.get(p.severidad, PatternFill())
    ws.cell(row=i, column=23).hyperlink = f'{RELIMG}/{p.imagen}'
ws.freeze_panes = 'B2'; ws.auto_filter.ref = f'A1:{get_column_letter(len(cols))}{len(pts) + 1}'

# ---------------- Exclusiones ----------------
ws = wb.create_sheet('Exclusiones')
ex = ch[ch.excluido != ''].sort_values(['excluido', 'test'])
cols = ['Motivo de exclusión', 'Prueba', 'UE', 'Abscisa', 'Red A', 'Elemento A', 'Categoría A', 'Red B', 'Elemento B', 'Categoría B',
        'Distancia (m)', 'Imagen', 'GUID choque']
header(ws, 1, cols, [60, 16, 8, 10, 12, 26, 16, 12, 26, 16, 10, 13, 38])
for i, p in enumerate(ex.itertuples(), 2):
    vals = [p.excluido, p.test, p.UE_txt, p.abscisa, p.red1, p.elemento1, p.categoria1, p.red2, p.elemento2, p.categoria2, p.dist, p.imagen, p.guid]
    for j, v in enumerate(vals, 1): ws.cell(row=i, column=j, value=v)
    ws.cell(row=i, column=12).hyperlink = f'{RELIMG}/{p.imagen}'
ws.freeze_panes = 'B2'; ws.auto_filter.ref = f'A1:M{len(ex) + 1}'

# ---------------- Limitaciones y fuentes ----------------
ws = wb.create_sheet('Limitaciones_y_fuentes'); ws.column_dimensions['A'].width = 4; ws.column_dimensions['B'].width = 150
title(ws, 'Limitaciones de cobertura y fuentes normativas', '')
txt = [
    ('Limitaciones', None),
    ('•', 'TEL y la prueba ELM–TEL solo existen en UE 234–235: en las demás UE la ausencia de choques con TEL es falta de modelo, no ausencia de conflicto.'),
    ('•', 'D04_GAS, S04_GAS y DB10_GAS_TEL dieron 0 choques físicos. Gas existente vs proyectado sí incumple separación 0,30 m (D04B, S04B).'),
    ('•', 'Los modelos 541 de Calle 72 no tienen parámetro de estado en parte de sus elementos; esos elementos (SE_*) no entran en las pruebas.'),
    ('•', '"Fase de creación" no es confiable entre modelos; el estado se tomó del parámetro Element_status-Estado_del_elemento.'),
    ('•', 'Exclusiones de conexión/empalme son probables, no certezas: quedan listadas con imagen en la hoja Exclusiones para revisión.'),
    ('•', 'Separaciones mínimas de ACU/ALC (EAAB NS-012, NS-139), energía (Enel) y telecom (operadores) pendientes: aún sin pruebas de separación.'),
    ('•', 'Secuencia constructiva: requiere verificación en campo (¿existe?, ¿en servicio?) y clasificación matriz/secundaria (TAR-EMB vs Concesionario).'),
    ('Fuentes normativas', None),
    ('•', 'NTC 3728: redes de gas a ≥ 0,30 m de otras redes, incluidas otras redes de gas — citada en EPLMB-EML-E6-RGA-0001_R0 (E06-4C) p. 5 y compilado L2MB "Redes de servicio" p. 13.'),
    ('•', 'NTC 3728: profundidad PE 0,60 m en vía / 0,50 m en zona verde · API 1102: acero en cruces 1,2 m — E06-4C p. 5.'),
    ('•', 'EAAB NS-012 (cruces e interferencias) y NS-139 (derecho de vía) — exigidas por EAAB según IDU, Normas SISTEC y recomendaciones generales, p. 2, 10, 13.'),
    ('•', 'Contrato de Concesión 163 de 2019, Apéndice Técnico 13 y su Anexo 3 — pendiente de conseguir.'),
]
for i, (a, b) in enumerate(txt, 4):
    if b is None:
        ws.cell(row=i, column=1, value=a).font = Font(bold=True, size=12, color=NAVY)
    else:
        ws.cell(row=i, column=1, value=a); ws.cell(row=i, column=2, value=b).alignment = WR
ws.cell(row=i + 2, column=2, value='Ayuda operativa: la responsabilidad de las decisiones es de quien da la orden.').font = Font(italic=True, size=8, color='7B86A0')

wb.save(OUT)
print('OK', OUT, os.path.getsize(OUT) // 1024 // 1024, 'MB', len(wb.sheetnames), 'hojas')
