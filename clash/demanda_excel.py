# Matriz BIM WF6 COORD V02 (análisis para la demanda) con el mismo diseño de la matriz anterior (excel3.py):
# logo, Artifakt Element Light, encabezados navy, resumen con gráficos, "Todos los puntos" con vista 3D,
# y por UE tres hojas (EXI-PRO, PRO-PRO, SECUENCIA) con 1) tabla por tipo, 2) detalle con vista 3D, 3) perfil longitudinal.
# Uso: python demanda_excel.py <dir_proc> <dir_imagenes> <salida.xlsx> <ruta_relativa_imagenes_desde_xlsx>
import sys, os, numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.drawing.image import Image as XImg
from openpyxl.chart import BarChart, PieChart, Reference
from openpyxl.chart.series import DataPoint
from openpyxl.chart.label import DataLabelList
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.drawing.spreadsheet_drawing import TwoCellAnchor, AnchorMarker
from openpyxl.utils.units import pixels_to_EMU as px
from PIL import Image as PImg

PROC, IMGDIR, OUT, RELIMG = sys.argv[1:5]
LOGO = os.path.join(PROC, 'logo_termotecnica.png'); TH = os.path.join(PROC, 'thumbs'); PF = os.path.join(PROC, 'perfiles')
os.makedirs(TH, exist_ok=True); os.makedirs(PF, exist_ok=True)
p = pd.read_pickle(os.path.join(PROC, 'demanda_puntos.pkl'))
ch = pd.read_pickle(os.path.join(PROC, 'demanda_choques.pkl'))
ue = pd.read_csv(os.path.join(PROC, 'UE_BRT_MIXTOS_WF6.csv')).set_index('UE_MIXTOS')
ue['Descripcion'] = ue.Descripcion.str.replace('Heroes', 'Héroes')
pil = pd.read_csv(os.path.join(PROC, 'pilas_estacion.csv'), index_col=0).iloc[:, 0].dropna()
OFICIO = {235, 240, 242}
GR = ['EXI_vs_PRO', 'PRO_vs_PRO', 'SECUENCIA']
HOJA = {'EXI_vs_PRO': 'EXI-PRO', 'PRO_vs_PRO': 'PRO-PRO', 'SECUENCIA': 'SECUENCIA'}
GTXT = {'EXI_vs_PRO': 'Existente que permanece vs proyectada (misma red)',
        'PRO_vs_PRO': 'Proyectada vs proyectada entre disciplinas + separación de gas',
        'SECUENCIA': 'Secuencia constructiva: red a retirar / trasladar vs proyectada'}

# ---------- estilo de referencia (igual a excel3.py) ----------
FN = 'Artifakt Element Light'; NAVY = '1F3864'; TOT = 'D9E1F2'; GRAYT = '595959'
def fnt(sz=9, b=False, c=None, u=None): return Font(name=FN, size=sz, bold=b, color=c, underline=u)
def fill(c): return PatternFill('solid', fgColor=c)
sd = Side(style='thin', color='BFBFBF'); BR = Border(left=sd, right=sd, top=sd, bottom=sd)
CEN = Alignment(horizontal='center', vertical='center', wrap_text=True); LFT = Alignment(horizontal='left', vertical='center', wrap_text=True)
EST = {'Proyectada': ('Proyectada', 'E2EFDA', '375623'), 'Existente – mantener': ('Existente – mantener', 'DDEBF7', '1F3864'),
       'Existente – intervenir': ('Existente – intervenir', 'FCE4D6', '833C0B'), 'Existente – sin acción definida': ('Existente – sin acción', 'FFF2CC', '7F6000'),
       'Existente – retirar': ('Existente – retirar', 'EDEDED', '404040'), 'Existente – trasladar': ('Existente – trasladar', 'E4DFEC', '5B2C6F'),
       'Sin estado en modelo': ('Sin estado en modelo', 'F8CBAD', '9C0006')}
SEV = {'Alta': ('FFC7CE', '9C0006'), 'Media': ('FFEB9C', '9C5700'), 'Baja': ('C6EFCE', '006100')}
CORTO = {'Alcantarillado': 'Alcantarillado', 'Acueducto': 'Acueducto', 'Energía': 'Energía', 'Telecomunicaciones': 'Telecom.',
         'Gas natural': 'Gas', 'Alumbrado público': 'Alumbrado'}
JER = {'Alcantarillado': 1, 'Acueducto': 2, 'Gas natural': 3, 'Energía': 4, 'Alumbrado público': 5, 'Telecomunicaciones': 6}

def place(ws, path, col, row, w, h, ox=4, oy=4):
    im = XImg(path); im.width = w; im.height = h
    a = TwoCellAnchor(editAs='oneCell'); a._from = AnchorMarker(col=col - 1, colOff=px(ox), row=row - 1, rowOff=px(oy))
    a.to = AnchorMarker(col=col - 1, colOff=px(ox + w), row=row - 1, rowOff=px(oy + h)); im.anchor = a; ws.add_image(im)
def title(ws, t, s, logo_col):
    ws.sheet_view.showGridLines = False; ws.sheet_view.zoomScale = 85
    ws['A1'] = t; ws['A1'].font = fnt(13, True, NAVY); ws['A2'] = s; ws['A2'].font = fnt(9, False, GRAYT)
    ws.row_dimensions[1].height = 16.5; ws.row_dimensions[2].height = 16.5
    lg = XImg(LOGO); lg.width = 171; lg.height = 45; ws.add_image(lg, f'{L(logo_col)}1')
def hdr(ws, r, names, h=45):
    for j, n in enumerate(names, 1):
        c = ws.cell(r, j, n); c.font = fnt(9, True, 'FFFFFF'); c.fill = fill(NAVY); c.alignment = CEN; c.border = BR
    ws.row_dimensions[r].height = h
def cell(ws, r, c, v, al=CEN, b=False, col=None, bg=None):
    x = ws.cell(r, c, v); x.font = fnt(9, b, col); x.alignment = al; x.border = BR
    if bg: x.fill = fill(bg)
    return x
def sect(ws, r, t):
    c = ws.cell(r, 1, t); c.font = fnt(11, True, NAVY); ws.row_dimensions[r].height = 20
def page(ws, rep=None, land=True):
    ws.page_setup.orientation = 'landscape' if land else 'portrait'; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True; ws.page_margins.left = ws.page_margins.right = 0.3
    ws.oddFooter.left.text = 'Termotécnica Coindustrial · Coordinación BIM WF6 – PLMB'; ws.oddFooter.left.size = 7
    ws.oddFooter.right.text = '&P / &N'; ws.oddFooter.right.size = 7
    if rep: ws.print_title_rows = rep
def ab(m): return f'K{int(m // 1000)}+{int(m % 1000):03d}'

# ---------- campos derivados ----------
p['UE_txt'] = p.UE_BRT.astype(int).astype(str) + '/' + p.UE.astype(int).astype(str)
p['tipo'] = p.red1.map(CORTO) + ' vs ' + p.red2.map(CORTO)
def eltxt(e, dm):
    s = str(e) if e == e else ''
    return s + (f'  Ø{dm:.3f} m' if dm == dm and dm else '')
p['el1'] = [eltxt(a, b) for a, b in zip(p.elemento1, p.diametro_m1)]; p['el2'] = [eltxt(a, b) for a, b in zip(p.elemento2, p.diametro_m2)]
p['rede1'] = p.red1 + ' – ' + p.empresa1; p['rede2'] = p.red2 + ' – ' + p.empresa2
p['sev'] = p.severidad
p['dist'] = np.where(p.min_sep_m.notna(), p.min_sep_m, -p.max_pen_m).round(3)
p['z'] = p.z.round(2)
pn, ps = pil.index.values, pil.values.astype(float)
p['pila_ref'] = [pn[np.abs(ps - s).argmin()] if len(ps) else '' for s in p.abscisa_m]
def ccat(r):
    if 'Gas natural' in (r.red1, r.red2): return 'Con red de gas (Vanti)'
    h = sum(x in ('Alcantarillado', 'Acueducto') for x in (r.red1, r.red2))
    return {2: 'Húmeda vs húmeda (EAAB)', 1: 'Húmeda vs seca', 0: 'Seca vs seca (Enel/TEL)'}[h]
p['categoria_cruce'] = p.apply(ccat, axis=1)
def alt(r):
    a, b = (r.red1, r.red2) if JER.get(r.red1, 9) <= JER.get(r.red2, 9) else (r.red2, r.red1)
    if r.tipo_prueba.startswith('Separación'):
        return ('Garantizar separación ≥ 0,30 m a la red de gas (NTC 3728): ajustar cota o trazado de la red que cruza; si no es viable, '
                'protección mecánica (placa o encamisado) concertada con Vanti.', 'Diseñador (Metro/ML1) + Vanti')
    if r.grupo == 'SECUENCIA':
        return ('Verificar en campo si la red a retirar/trasladar sigue en servicio. Si sí: red provisional o by-pass y secuenciar su retiro '
                'antes de construir la proyectada (costo y plazo).', 'EMB (TAR) si es red matriz · Concesionario si es secundaria + empresa')
    if r.criterio_severidad.startswith('Estructura proyectada'):
        return ('Verificar en plano si la estructura proyectada reemplaza a la existente (estado mal asignado en el modelo) o si es superposición real.',
                'Diseñador (Metro/ML1) + empresa propietaria')
    if r.grupo == 'EXI_vs_PRO':
        return (f'Red proyectada contra red existente de la misma disciplina que permanece: ajustar cota o trazado de la proyectada, '
                f'o redefinir la existente (retiro/empalme). Requiere ajuste del diseñador.', 'Diseñador (Metro/ML1) + empresa propietaria')
    mover = b if JER.get(a, 9) < JER.get(b, 9) else 'red de menor jerarquía'
    return (f'Incompatibilidad entre diseños: prevalece {a} (mayor jerarquía); ajustar cota o trazado de {mover}. '
            f'Requiere ajuste del diseñador y no objeción.', 'Diseñador (Metro/ML1) + empresas')
r = p.apply(alt, axis=1); p['alternativa_preliminar'] = [x[0] for x in r]; p['responsable_sugerido'] = [x[1] for x in r]
for k in ['plano', 'rev', 'obs', 'campo', 'serv', 'matriz']: p[k] = ''
p['conf'] = 'Pendiente'; p['gest'] = 'Abierto'
p['ver'] = 'Abrir'
p = p.sort_values(['UE', 'grupo', 'abscisa_m']).reset_index(drop=True)

def thumb(r):
    t = os.path.join(TH, f'{r.id_punto}.jpg')
    if not os.path.exists(t):
        f = os.path.join(IMGDIR, r.imagen); im = PImg.open(f).convert('RGB'); w, h = im.size; c = int(min(w, h) * 0.72)
        im = im.crop(((w - c) // 2, (h - c) // 2, (w + c) // 2, (h + c) // 2)); im.thumbnail((180, 180)); im.save(t, quality=68)
    return t

COLS = [('Vista 3D', None, 17), ('ID punto', 'id_punto', 14), ('UE', 'UE_txt', 8), ('Abscisa', 'abscisa', 9), ('Costado', 'costado', 10),
        ('Entre calles', 'entre_calles', 17), ('Pila ref.', 'pila_ref', 8), ('Tipo de interferencia', 'tipo', 20),
        ('Red 1 – Empresa', 'rede1', 20), ('Estado red 1', 'estado1', 15), ('Elemento 1', 'el1', 26),
        ('Red 2 – Empresa', 'rede2', 20), ('Estado red 2', 'estado2', 15), ('Elemento 2', 'el2', 26),
        ('Prueba', 'test', 15), ('Criterio de severidad', 'criterio_severidad', 30), ('Severidad', 'sev', 9), ('Nivel', 'nivel', 13),
        ('Distancia (m)\n(− = penetración)', 'dist', 11), ('Cota (msnm)', 'z', 9), ('Ver imagen', 'ver', 8),
        ('Alternativa preliminar de solución', 'alternativa_preliminar', 48), ('Responsable sugerido', 'responsable_sugerido', 20),
        ('Plano de diseño', 'plano', 14), ('Revisión', 'rev', 8), ('Confirmado en plano', 'conf', 11)]
SEQC = [('¿Existe en campo?', 'campo', 10), ('¿En servicio?', 'serv', 10), ('Matriz / secundaria', 'matriz', 11)]
TAIL = [('Estado de gestión', 'gest', 13), ('Observaciones', 'obs', 24)]
LEFTK = ('entre_calles', 'tipo', 'rede1', 'rede2', 'el1', 'el2', 'criterio_severidad', 'alternativa_preliminar', 'responsable_sugerido', 'obs')
YEL = ('plano', 'rev', 'conf', 'campo', 'serv', 'matriz', 'gest')

def detalle(ws, q, r0, with_ue=True, seq=False):
    cols = [c for c in COLS if with_ue or c[1] != 'UE_txt'] + (SEQC if seq else []) + TAIL
    hdr(ws, r0, [c[0] for c in cols])
    for j, (_, _, w) in enumerate(cols, 1): ws.column_dimensions[L(j)].width = w
    rr = r0 + 1
    for _, x in q.iterrows():
        ws.row_dimensions[rr].height = 68
        for j, (n, k, _) in enumerate(cols, 1):
            if n == 'Vista 3D':
                cell(ws, rr, j, None); place(ws, thumb(x), j, rr, 84, 84, 22, 3); continue
            v = x[k]
            if isinstance(v, (float, np.floating)): v = None if np.isnan(v) else round(float(v), 3)
            al = LFT if k in LEFTK else CEN
            if k in ('estado1', 'estado2'):
                t, bg, fg = EST.get(v, (v, 'FFFFFF', '000000')); cell(ws, rr, j, t, al, True, fg, bg)
            elif k == 'sev': cell(ws, rr, j, v, al, True, SEV[v][1], SEV[v][0])
            elif k == 'id_punto': cell(ws, rr, j, v, al, True, NAVY)
            elif k == 'ver':
                c = cell(ws, rr, j, 'Abrir'); c.hyperlink = f'{RELIMG}/{x.imagen}'; c.font = fnt(9, False, '0563C1', 'single')
            elif k in YEL: cell(ws, rr, j, v or None, al, False, None, 'FFFDE7')
            else: cell(ws, rr, j, v, al)
        rr += 1
    last = rr - 1
    if last >= r0 + 1:
        ws.auto_filter.ref = f'A{r0}:{L(len(cols))}{last}'
        keys = [c[1] for c in cols]
        dv = DataValidation(type='list', formula1='"Abierto,En verificación de campo,Solución propuesta,Resuelto,No aplica"', allow_blank=True)
        gi = keys.index('gest') + 1; dv.add(f'{L(gi)}{r0 + 1}:{L(gi)}{last}'); ws.add_data_validation(dv)
        dv2 = DataValidation(type='list', formula1='"Sí,No,Pendiente"', allow_blank=True); ws.add_data_validation(dv2)
        for k in ('conf', 'campo', 'serv'):
            if k in keys: i = keys.index(k) + 1; dv2.add(f'{L(i)}{r0 + 1}:{L(i)}{last}')
        if 'matriz' in keys:
            dv3 = DataValidation(type='list', formula1='"Red matriz (TAR-EMB),Red secundaria (Concesionario),Por confirmar"', allow_blank=True)
            ws.add_data_validation(dv3); i = keys.index('matriz') + 1; dv3.add(f'{L(i)}{r0 + 1}:{L(i)}{last}')
    return last, len(cols)

# ---------- perfiles longitudinales por UE y grupo ----------
COL = {'Húmeda vs húmeda (EAAB)': '#1f5fbf', 'Húmeda vs seca': '#7b3fbf', 'Seca vs seca (Enel/TEL)': '#e08a00', 'Con red de gas (Vanti)': '#d62728'}
SZ = {'Alta': 38, 'Media': 20, 'Baja': 10}
def perfil(u, g, q):
    r = ue.loc[u]; a0, a1 = r.Abs_inicio_m, r.Abs_fin_m
    if len(q): a0, a1 = min(a0, q.abscisa_m.min() - 5), max(a1, q.abscisa_m.max() + 5)
    fig, ax = plt.subplots(figsize=(15, 5.2), dpi=150)
    for c, col in COL.items():
        k = q[q.categoria_cruce == c]
        ax.scatter(k.abscisa_m, k.z, s=k.sev.map(SZ).astype(float), c=col, alpha=.75, edgecolors='white', linewidths=.4, label=f'{c} ({len(k)})')
    for name, st in pil.items():
        if a0 - 5 <= st <= a1 + 5:
            ax.axvline(st, color='#999', lw=.5, ls=':'); ax.text(st, 1.01, name, transform=ax.get_xaxis_transform(), rotation=90, fontsize=6, ha='center', va='bottom', color='#555')
    ax.axvspan(r.Abs_inicio_m, r.Abs_fin_m, color='#dce5fa', alpha=.25, lw=0)
    ax.set_xlim(a0 - 10, a1 + 10)
    ticks = np.arange(np.ceil(a0 / 25) * 25, a1 + 1, 50); ax.set_xticks(ticks); ax.set_xticklabels([ab(v) for v in ticks], fontsize=7, rotation=45)
    ax.set_ylabel('Cota (m.s.n.m.)'); ax.grid(alpha=.25)
    ax.set_title(f'Perfil longitudinal – UE {int(r.UE_BRT)}/{u} ({r.Descripcion}) – {GTXT[g]} – {len(q)} puntos', fontsize=10, pad=28)
    ax.legend(fontsize=7, loc='upper left', bbox_to_anchor=(1.005, 1), frameon=False, title='Tamaño = severidad\nFranja azul = límites de la UE', title_fontsize=7)
    fig.tight_layout(); f = os.path.join(PF, f'Perfil_UE{u}_{HOJA[g]}.png'); fig.savefig(f); plt.close(fig); return f

wb = Workbook()
# =================== RESUMEN POR UE ===================
ws = wb.active; ws.title = 'Resumen por UE'
title(ws, 'WF6 – Línea 1 Metro de Bogotá · Matriz BIM de interferencias de redes – análisis para reclamo (V02)',
      'Av. Caracas K18+960 – K23+016 · UE 233 a 243 · Federado WF6_FED_COORD_V02 · Clash Detective 30-nov-2026 · 27 pruebas red vs red · Corte 30-nov-2026', 21)
H = ['UE', 'BRT', 'Abscisa inicio', 'Abscisa fin', 'Longitud (m)', 'Descripción', 'Oficio CCT-1130', 'Puntos totales',
     'EXI-PRO puntos', 'EXI-PRO alta', 'PRO-PRO puntos', 'PRO-PRO alta', 'SECUENCIA puntos', 'SECUENCIA alta',
     'Severidad alta', 'Severidad media', 'Severidad baja', 'EAAB (ALC/ACU)', 'Enel (ELM/AP)', 'Vanti (gas)', 'Telecom. (ETB/Mov./Tigo)',
     'Choques Navisworks', 'Choques excluidos', 'Puntos por cada 100 m']
hdr(ws, 4, H)
for j, w in enumerate([9, 7, 10, 10, 10, 34, 9, 10, 9, 9, 9, 9, 10, 10, 9, 9, 9, 10, 9, 9, 11, 10, 10, 10], 1): ws.column_dimensions[L(j)].width = w
TP = "'Todos los puntos'"
r = 5
for u, x in ue.sort_values('UE_BRT').iterrows():
    q = p[p.UE == u]; c_ = ch[ch.UE == u]
    def ne(keys): return int(((q.empresa1.isin(keys)) | (q.empresa2.isin(keys))).sum())
    def cf(g=None, s=None):
        f = f"=COUNTIFS({TP}!$C:$C,A{r}"
        if g: f += f",{TP}!$AF:$AF,\"{HOJA[g]}\""
        if s: f += f",{TP}!$Q:$Q,\"{s}\""
        return f + ')'
    vals = [f'{int(x.UE_BRT)}/{u}', int(x.UE_BRT), ab(x.Abs_inicio_m), ab(x.Abs_fin_m), int(x.Abs_fin_m - x.Abs_inicio_m), x.Descripcion.replace(' - ', ' – '),
            'Sí' if u in OFICIO else '', cf(), cf('EXI_vs_PRO'), cf('EXI_vs_PRO', 'Alta'), cf('PRO_vs_PRO'), cf('PRO_vs_PRO', 'Alta'), cf('SECUENCIA'), cf('SECUENCIA', 'Alta'),
            cf(None, 'Alta'), cf(None, 'Media'), cf(None, 'Baja'), ne(['EAAB']), ne(['Enel', 'Enel (AP)']), ne(['Vanti']), ne(['ETB', 'Movistar', 'Tigo']),
            len(c_), int((c_.excluido != '').sum()), f'=ROUND(H{r}/E{r}*100,1)']
    for j, v in enumerate(vals, 1):
        c = cell(ws, r, j, v, LFT if j == 6 else CEN, j == 8)
        if u in OFICIO and j in (1, 7): c.font = fnt(9, True, NAVY)
    r += 1
last = r - 1
for j in range(1, 25):
    c = cell(ws, r, j, None, CEN, True, None, TOT)
    if j == 1: c.value = 'TOTAL'
    elif j == 5 or 8 <= j <= 23: c.value = f'=SUBTOTAL(109,{L(j)}5:{L(j)}{last})'
    elif j == 24: c.value = f'=ROUND(H{r}/E{r}*100,1)'
tot = r
ws.auto_filter.ref = f'A4:X{last}'; ws.freeze_panes = 'C5'
ws.cell(tot + 1, 1, 'Filtre por UE, oficio o tramo: los totales se recalculan (SUBTOTAL). Una misma interferencia cuenta para las dos empresas involucradas. '
        'EXI-PRO = existente que permanece vs proyectada · PRO-PRO = proyectada vs proyectada + separación de gas · SECUENCIA = red a retirar/trasladar vs proyectada.').font = fnt(8, False, GRAYT)
RS = ws

# =================== DATOS DASHBOARD ===================
wd = wb.create_sheet('Datos dashboard')
title(wd, 'Datos de los gráficos y del dashboard', f'Distribuciones generales del WF6 ({len(p):,} puntos)'.replace(',', '.'), 12)
def auxtable(r0, c0, head, rows):
    for j, h in enumerate(head): cell(wd, r0, c0 + j, h, CEN, True, 'FFFFFF', NAVY)
    wd.row_dimensions[r0].height = 30
    for i, row in enumerate(rows, 1):
        for j, v in enumerate(row): cell(wd, r0 + i, c0 + j, v, LFT if j == 0 else CEN)
    return r0 + len(rows)
gc = p.grupo.value_counts()
a1 = 4; e1 = auxtable(a1, 1, ['Grupo de análisis', 'Puntos'], [(HOJA[g] + ' – ' + GTXT[g], int(gc.get(g, 0))) for g in GR])
st = pd.concat([p.estado1, p.estado2]).value_counts()
EORD = ['Proyectada', 'Existente – mantener', 'Existente – sin acción definida', 'Existente – retirar', 'Existente – trasladar', 'Existente – intervenir']
a2 = 4; e2 = auxtable(a2, 4, ['Estado de las redes involucradas', 'Elementos'], [(EST[k][0], int(st.get(k, 0))) for k in EORD if st.get(k, 0)])
cc = p.categoria_cruce.value_counts()
a3 = 4; e3 = auxtable(a3, 7, ['Tipo de cruce', 'Puntos'], [(k, int(v)) for k, v in cc.items()])
sv = p.sev.value_counts()
a4 = 4; e4 = auxtable(a4, 10, ['Severidad', 'Puntos'], [(k, int(sv.get(k, 0))) for k in ['Alta', 'Media', 'Baja']])
tp = p.tipo.value_counts()
a5 = 16; e5 = auxtable(a5, 1, ['Tipo de interferencia (par de redes)', 'Puntos'], [(k, int(v)) for k, v in tp.items()])
for col, w in zip('ABCDEFGHIJK', [44, 10, 3, 30, 10, 3, 30, 10, 3, 12, 10]): wd.column_dimensions[col].width = w

# ---------- gráficos en el resumen ----------
ws = RS
BLUES = ['14284B', '253A5B', '364B6C', '475C7C', '586E8C', '68809C', '8EA2BC', 'B4C4D8']
CW, CH = 18.5, 8.6
def bar(t, data_cols, cats, anchor, colors, stacked=True, ytitle='Puntos'):
    c_ = BarChart(); c_.type = 'col'; c_.title = t
    if stacked: c_.grouping = 'stacked'; c_.overlap = 100
    for c0 in data_cols: c_.add_data(Reference(ws, min_col=c0, min_row=4, max_row=last), titles_from_data=True)
    c_.set_categories(cats)
    for s_, col in zip(c_.series, colors): s_.graphicalProperties.solidFill = col; s_.graphicalProperties.line.noFill = True
    c_.y_axis.title = ytitle; c_.x_axis.title = 'UE (BRT)'; c_.width = CW; c_.height = CH; c_.legend.position = 'b'; c_.legend.overlay = False
    c_.roundedCorners = False; c_.x_axis.delete = False; c_.y_axis.delete = False; c_.y_axis.majorGridlines = None; c_.gapWidth = 60
    ws.add_chart(c_, anchor)
catUE = Reference(ws, min_col=2, min_row=5, max_row=last)
R1 = tot + 3; R2 = R1 + 19; R3 = R2 + 19; R4 = R3 + 19
bar('Puntos por UE y severidad', [15, 16, 17], catUE, f'A{R1}', ['1F3864', '5B8CC9', 'BDD7EE'])
bar('Puntos por UE y grupo de análisis', [9, 11, 13], catUE, f'J{R1}', ['14284B', '68809C', 'B4C4D8'])
bar('Puntos por empresa de servicios públicos y UE', [18, 19, 20, 21], catUE, f'A{R2}', ['1F3864', '5B8CC9', '9DC3E6', 'D9E1F2'], stacked=False)
bar('Severidad alta por grupo y UE', [10, 12, 14], catUE, f'J{R2}', ['C00000', 'E06666', 'F4B6B6'], stacked=False)
def pie(t, c0, r0, r1, anchor, colors):
    c_ = PieChart(); c_.title = t
    c_.add_data(Reference(wd, min_col=c0 + 1, min_row=r0, max_row=r1), titles_from_data=True); c_.set_categories(Reference(wd, min_col=c0, min_row=r0 + 1, max_row=r1))
    s_ = c_.series[0]
    for i, col in enumerate(colors[:r1 - r0]):
        pt = DataPoint(idx=i); pt.graphicalProperties.solidFill = col; pt.graphicalProperties.line.solidFill = 'FFFFFF'; s_.dPt.append(pt)
    s_.dLbls = DataLabelList(); s_.dLbls.showPercent = True; s_.dLbls.showVal = False; s_.dLbls.showCatName = False; s_.dLbls.showSerName = False; s_.dLbls.showLeaderLines = True
    c_.width = CW; c_.height = CH; c_.legend.position = 'r'; c_.legend.overlay = False; c_.roundedCorners = False
    ws.add_chart(c_, anchor)
pie('Grupo de análisis (WF6)', 1, a1, e1, f'A{R3}', ['14284B', '68809C', 'B4C4D8'])
pie('Estado de las redes involucradas (WF6)', 4, a2, e2, f'J{R3}', ['548235', '1F3864', 'BF8F00', '7F7F7F', '7030A0', 'C55A11'])
pie('Tipo de cruce (WF6)', 7, a3, e3, f'A{R4}', BLUES)
pie('Severidad (WF6)', 10, a4, e4, f'J{R4}', ['C00000', 'FFC000', '70AD47'])
page(ws)

# =================== CRITERIOS DE SEVERIDAD ===================
ws = wb.create_sheet('Criterios de severidad')
title(ws, 'Criterios de severidad y depuración', 'Reglas escritas y reproducibles: consecuencia del conflicto × dificultad de resolverlo sin rediseño. Umbrales aprobados el 30-nov-2026.', 4)
CR = [('Alta', 'N1 – Reclamo', 'Choque físico con penetración ≥ 2 cm y cualquiera de: alcantarillado por gravedad · cámara/pozo/caja/válvula · contacto físico con gas · '
       'ambas redes ≥ 0,15 m (6") con penetración ≥ 5 cm. Separación de gas con contacto (distancia ≤ 0).', 'Error de diseño que exige rediseño; va al reclamo previa confirmación en plano.'),
      ('Media', 'N2 – Reclamo con soporte', 'Separación con red de gas entre 0 y 0,30 m (NTC 3728) · una red ≥ 6" contra otra red · acueducto con penetración ≥ 5 cm · '
       'estructura proyectada sobre estructura existente que se mantiene (verificar si es reemplazo).', 'Requiere solución técnica concertada con el operador.'),
      ('Baja', 'N3 – Anexo', 'Penetración < 2 cm (tolerancia de modelado) · ductos o tuberías flexibles < 6".', 'Resoluble en obra: se documenta, no se reclama.'),
      ('Alta', 'SECUENCIA', 'Red de gas, cámara/pozo/caja o posible red matriz (≥ 12") a retirar/trasladar que ocupa el espacio de la proyectada.', 'Provisional o by-pass obligado si sigue en servicio.'),
      ('Media', 'SECUENCIA', 'Otra red a retirar/trasladar con penetración ≥ 2 cm.', 'Provisional si sigue en servicio (verificar en campo).'),
      ('Baja', 'SECUENCIA', 'Penetración < 2 cm.', 'Tolerancia de modelado.')]
hdr(ws, 4, ['Severidad', 'Nivel / grupo', 'Condición', 'Uso'], 30)
for j, w in enumerate([11, 22, 100, 50], 1): ws.column_dimensions[L(j)].width = w
for i, (s_, n_, c_, u_) in enumerate(CR, 5):
    cell(ws, i, 1, s_, CEN, True, SEV[s_][1], SEV[s_][0]); cell(ws, i, 2, n_, CEN, True, NAVY); cell(ws, i, 3, c_, LFT); cell(ws, i, 4, u_, LFT)
    ws.row_dimensions[i].height = 45
rr = 5 + len(CR) + 1; sect(ws, rr, 'Depuración aplicada después de correr Navisworks (no se oculta nada: ver hoja Exclusiones)')
hdr(ws, rr + 1, ['Choques', 'Motivo', '', ''], 22)
for i, (k, v) in enumerate(ch[ch.excluido != ''].excluido.value_counts().items(), rr + 2):
    cell(ws, i, 1, int(v), CEN, True); cell(ws, i, 2, k, LFT); ws.merge_cells(start_row=i, start_column=2, end_row=i, end_column=4); ws.row_dimensions[i].height = 22
rr = i + 2; sect(ws, rr, 'Notas')
for i, t in enumerate(['Umbrales: tolerancia de modelado 2 cm · penetración relevante 5 cm · red rígida ≥ 0,15 m (6") · posible red matriz ≥ 0,30 m (12", confirmar con EAAB) · separación gas 0,30 m (NTC 3728).',
                       'Jerarquía para definir qué red se mueve: ALC gravedad > ACU > gas > energía > alumbrado > telecom.',
                       'Pruebas con tolerancia 0,01 m (choque) y 0,30 m (separación de gas). El filtro "resoluble en obra" se aplica después y queda documentado.',
                       'Ningún punto Alta va al reclamo sin confirmarlo contra el plano de diseño firmado (número de plano y revisión). Este material no es asesoría legal.'], rr + 1):
    cell(ws, i, 1, '•'); cell(ws, i, 2, t, LFT); ws.merge_cells(start_row=i, start_column=2, end_row=i, end_column=4); ws.row_dimensions[i].height = 30
page(ws)

# =================== TODOS LOS PUNTOS ===================
ws = wb.create_sheet('Todos los puntos')
title(ws, f'Todos los puntos de interferencia – WF6 ({len(p):,})'.replace(',', '.'),
      'Una fila por punto · Vista 3D desde Navisworks · use los filtros de encabezado (UE, grupo, tipo, estado, severidad, prueba…)', 24)
COLS_ALL = COLS + SEQC + TAIL + [('Grupo', 'grupo_h', 11)]
p['grupo_h'] = p.grupo.map(HOJA)
COLS_bak = COLS; SEQ_bak = SEQC; TAIL_bak = TAIL
# Todos los puntos: columnas COLS + SEQC + TAIL + Grupo (la columna Grupo queda en AE para los COUNTIFS del resumen)
def detalle_all(ws, q, r0):
    global TAIL
    TAIL = TAIL_bak + [('Grupo', 'grupo_h', 11)]
    out = detalle(ws, q, r0, True, True); TAIL = TAIL_bak; return out
lr, nc = detalle_all(ws, p, 4); ws.freeze_panes = 'C5'; page(ws, '4:4')
assert ws.cell(4, 32).value == "Grupo" and ws.cell(4, 17).value == 'Severidad' and ws.cell(4, 3).value == 'UE', [ws.cell(4, k).value for k in (3, 17, 32)]

# =================== HOJAS POR UE (3 por UE) ===================
for u, x in ue.sort_values('UE_BRT').iterrows():
    for g in GR:
        q = p[(p.UE == u) & (p.grupo == g)]
        ws = wb.create_sheet(f'UE {int(x.UE_BRT)}-{u} {HOJA[g]}')
        title(ws, f'UE {int(x.UE_BRT)}/{u} – {x.Descripcion.replace(" - ", " – ")} ({ab(x.Abs_inicio_m)} – {ab(x.Abs_fin_m)}) · {GTXT[g]}',
              f'{len(q)} puntos · {int((q.sev == "Alta").sum())} de severidad alta · {int((q.sev == "Media").sum())} media · {int((q.sev == "Baja").sum())} baja'
              + (' · UE objeto del oficio CCT-ENV-COR-2026-1130' if u in OFICIO else ''), 23)
        sect(ws, 4, '1. Interferencias por tipo')
        hdr(ws, 5, ['Tipo de interferencia', 'Puntos', 'Alta', 'Media', 'Baja', 'Choque físico', 'Separación gas < 0,30 m', 'Pruebas', 'Empresas involucradas'], 36)
        rr = 6
        for tp_, gq in sorted(q.groupby('tipo'), key=lambda kv: -len(kv[1])):
            emps = ', '.join(sorted(set(gq.empresa1) | set(gq.empresa2)))
            vals = [tp_, len(gq), int((gq.sev == 'Alta').sum()), int((gq.sev == 'Media').sum()), int((gq.sev == 'Baja').sum()),
                    int(gq.tipo_prueba.str.startswith('Choque').sum()), int(gq.tipo_prueba.str.startswith('Separación').sum()), ', '.join(sorted(gq.test.unique())), emps]
            for j, v in enumerate(vals, 1): cell(ws, rr, j, v, LFT if j in (1, 8, 9) else CEN, j == 2)
            ws.row_dimensions[rr].height = 26; rr += 1
        for j in range(1, 10):
            c = cell(ws, rr, j, None, CEN, True, None, TOT)
            if j == 1: c.value = 'TOTAL'
            elif 2 <= j <= 7: c.value = f'=SUM({L(j)}6:{L(j)}{rr - 1})' if rr > 6 else 0
        ws.row_dimensions[rr].height = 18
        rr += 2
        sect(ws, rr, '2. Detalle de interferencias con vista 3D (filtre por encabezado)'); rr += 1
        if len(q):
            lr, nc = detalle(ws, q, rr, False, g == 'SECUENCIA')
        else:
            ws.cell(rr, 1, 'Sin puntos en esta UE para este grupo (ver limitaciones de cobertura).').font = fnt(9, False, GRAYT); lr = rr
        ws.column_dimensions['A'].width = 20
        rp = lr + 2; sect(ws, rp, '3. Perfil longitudinal de interferencias (cota del punto vs abscisa; pilas del viaducto)')
        im = XImg(perfil(u, g, q)); im.width = 1350; im.height = 468; ws.add_image(im, f'A{rp + 1}')
        page(ws)

# =================== EXCLUSIONES ===================
ws = wb.create_sheet('Exclusiones')
ex = ch[ch.excluido != ''].sort_values(['excluido', 'test'])
title(ws, f'Choques excluidos del reporte ({len(ex):,})'.replace(',', '.'), 'Transparencia del filtro: cada choque descartado con su motivo e imagen de Navisworks', 10)
EC = [('Motivo de exclusión', 'excluido', 50), ('Prueba', 'test', 15), ('UE', 'UE_txt', 8), ('Abscisa', 'abscisa', 9), ('Red 1', 'red1', 14), ('Elemento 1', 'elemento1', 26),
      ('Categoría 1', 'categoria1', 16), ('Red 2', 'red2', 14), ('Elemento 2', 'elemento2', 26), ('Categoría 2', 'categoria2', 16), ('Distancia (m)', 'dist', 10), ('Ver imagen', 'imagen', 9)]
hdr(ws, 4, [c[0] for c in EC], 30)
for j, (_, _, w) in enumerate(EC, 1): ws.column_dimensions[L(j)].width = w
for i, x in enumerate(ex.itertuples(), 5):
    for j, (_, k, _) in enumerate(EC, 1):
        v = getattr(x, k)
        if k == 'imagen':
            c = cell(ws, i, j, 'Abrir'); c.hyperlink = f'{RELIMG}/{v}'; c.font = fnt(9, False, '0563C1', 'single')
        else: cell(ws, i, j, v, LFT if k in ('excluido', 'elemento1', 'elemento2') else CEN)
    ws.row_dimensions[i].height = 26
ws.auto_filter.ref = f'A4:L{4 + len(ex)}'; ws.freeze_panes = 'B5'; page(ws, '4:4')

# =================== HALLAZGOS ===================
ws = wb.create_sheet('Hallazgos de los modelos')
title(ws, 'Hallazgos de calidad de los modelos BIM recibidos', 'Condicionan la confiabilidad del análisis · se solicitan a ML1 para la siguiente versión de los modelos', 6)
HH = [('Conexiones de diseño que el modelo registra como choques', 'ACU, ALC y ELM (tubería que entra en accesorio/pozo/cámara de la misma red)', '821 choques excluidos como probables conexiones (p. ej. 202 de 204 en D01_ACU)', 'Modelar empalmes con conectores; no superponer sólidos', 'ML1'),
      ('Estructuras proyectadas sobre estructuras existentes marcadas "mantener"', 'ALC (pozos de inspección)', 'Probables reemplazos con estado mal asignado; se reportan como Media "verificar"', 'Corregir Element_status (Remove/New) según plano', 'ML1'),
      ('Modelos 541 de Calle 72 sin parámetro Element_status', '6000-541-ALC, 6210-541-ALC, 6210-541-ACU, parte de 6230-541-HID', 'Elementos sin estado (SE_*) no entran en las pruebas', 'Diligenciar Element_status', 'ML1'),
      ('Ortografía inconsistente de parámetros', '"New-Proyectado" / "New - Nuevo"; "Remove-Retirar" / "Remove - Remover"; "Interference_number" / "Interference_Number"', 'Dificulta filtros automáticos', 'Normalizar según BEP/EIR', 'ML1'),
      ('Cobertura parcial de redes de telecomunicaciones', '6240-541-TEL-0001/0002/0003 (solo Calle 72)', 'Telecom. sin analizar en UE 233 y 236–243', 'Entregar modelos TEL del WF6 completo', 'ML1'),
      ('Ductos de energía modelados como armazón estructural', '6200-916-ELM-0001 (DRU_SFR_CONDUIT)', 'Categoría incorrecta; afecta búsquedas y cantidades', 'Corregir categoría', 'ML1'),
      ('Red de gas mayormente "Existente sin acción definida"', '6230-916-GAS', 'No se sabe si se mantiene, retira o traslada', 'Definir acción con Vanti', 'ML1 / Vanti'),
      ('Vínculos anidados y circulares; error al abrir subproyectos', '1100-215 ↔ 1150-215; 0000-217-EST', 'Riesgo de duplicidad de versiones', 'Depurar vínculos', 'ML1')]
hdr(ws, 4, ['N.º', 'Hallazgo', 'Modelo(s)', 'Impacto en el análisis', 'Acción solicitada', 'Responsable'], 30)
for i, h_ in enumerate(HH, 5):
    for j, v in enumerate((i - 4,) + h_, 1): cell(ws, i, j, v, LFT if j > 1 else CEN)
    ws.row_dimensions[i].height = 34
for j, w in enumerate([6, 40, 42, 38, 34, 12], 1): ws.column_dimensions[L(j)].width = w
page(ws)

# =================== LIMITACIONES Y FUENTES ===================
ws = wb.create_sheet('Limitaciones y fuentes')
title(ws, 'Limitaciones de cobertura y fuentes normativas', 'Lo que el modelo no permite concluir y el soporte normativo de cada criterio', 4)
LT = [('Limitación', 'TEL y la prueba ELM–TEL solo existen en UE 234–235: en las demás UE la ausencia de choques con TEL es falta de modelo, no ausencia de conflicto.'),
      ('Limitación', 'D04_GAS, S04_GAS y DB10_GAS_TEL dieron 0 choques físicos. Gas existente vs proyectado sí incumple la separación de 0,30 m (D04B, S04B).'),
      ('Limitación', 'Elementos sin estado en el modelo (SE_*) no entran en las pruebas.'),
      ('Limitación', 'Las exclusiones por conexión/empalme son probables, no certezas: quedan listadas con imagen en la hoja Exclusiones.'),
      ('Limitación', 'Separaciones mínimas de ACU/ALC (EAAB NS-012, NS-139), energía (Enel) y telecom (operadores) pendientes: aún sin pruebas de separación.'),
      ('Limitación', 'SECUENCIA requiere verificación en campo (¿existe?, ¿en servicio?) y clasificación matriz (TAR-EMB) / secundaria (Concesionario).'),
      ('Fuente', 'NTC 3728: redes de gas a ≥ 0,30 m de otras redes, incluidas otras de gas — citada en EPLMB-EML-E6-RGA-0001_R0 (E06-4C) p. 5 y compilado L2MB "Redes de servicio" p. 13.'),
      ('Fuente', 'NTC 3728: profundidad PE 0,60 m en vía / 0,50 m en zona verde · API 1102: acero en cruces 1,2 m — E06-4C p. 5.'),
      ('Fuente', 'EAAB NS-012 (cruces e interferencias) y NS-139 (derecho de vía) — exigidas por EAAB según IDU, Normas SISTEC y recomendaciones generales, p. 2, 10, 13.'),
      ('Fuente', 'Contrato de Concesión 163 de 2019, Apéndice Técnico 13 y su Anexo 3 — pendiente de conseguir.')]
hdr(ws, 4, ['Tipo', 'Descripción'], 24)
ws.column_dimensions['A'].width = 12; ws.column_dimensions['B'].width = 150
for i, (a, b) in enumerate(LT, 5):
    cell(ws, i, 1, a, CEN, True, NAVY if a == 'Fuente' else '9C5700'); cell(ws, i, 2, b, LFT); ws.row_dimensions[i].height = 26
ws.cell(i + 2, 2, 'Ayuda operativa: la responsabilidad de las decisiones es de quien da la orden.').font = fnt(8, False, GRAYT)
page(ws)

wb.move_sheet('Datos dashboard', offset=len(wb.sheetnames) - 1 - wb.sheetnames.index('Datos dashboard'))
for w in wb.worksheets:
    for k in range(1, w.max_row + 1):
        if w.row_dimensions[k].height is None: w.row_dimensions[k].height = 15
wb.save(OUT); print('OK', OUT, os.path.getsize(OUT) // 1024 // 1024, 'MB', len(wb.sheetnames), 'hojas')
