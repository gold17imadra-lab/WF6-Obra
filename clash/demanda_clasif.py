# Clasificación del análisis para la demanda (federado WF6_FED_COORD_V02, 30-nov-2026).
# Entrada: clashes_v02_ue.pkl (parse2.py + ue2.py) y el XML (para el href de las imágenes).
# Salida: demanda_choques.pkl (choque a choque) y demanda_puntos.pkl (agrupado a 1 m por prueba).
import sys, re, numpy as np, pandas as pd
from lxml import etree
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix

PKL, XML = sys.argv[1], sys.argv[2]

# ---------- umbrales (criterios de severidad aprobables) ----------
TOL_MODELADO = 0.02   # penetración < 2 cm = tolerancia de modelado -> Baja
PEN_ALTA     = 0.05   # penetración >= 5 cm entre redes de diámetro >= 0,15 m -> Alta
DIAM_RIGIDO  = 0.15   # 6"
DIAM_MATRIZ  = 0.30   # >= 12": posible red matriz (verificar con EAAB)
SEP_GAS      = 0.30   # NTC 3728

NET = {'ALC': ('Alcantarillado', 'EAAB'), 'ACU': ('Acueducto', 'EAAB'), 'ELM': ('Energía', 'Enel'),
       'ALP': ('Alumbrado público', 'Enel (AP)'), 'GAS': ('Gas natural', 'Vanti'), 'HID': ('Gas natural', 'Vanti'),
       'TEL': ('Telecomunicaciones', 'TEL')}
TELOP = {'0001': 'ETB', '0002': 'Movistar', '0003': 'Tigo'}
FAM = {'ALP': 'ELM', 'HID': 'GAS'}   # familias de red para "misma disciplina"

def obj(model, path):
    parts = str(path).split(' > ')
    model = str(model)
    if 'BIM-MO' in model:
        model, parts = parts[0], parts[1:]
    m = re.search(r'L1T1-(\d{4})-(\d{3})-CON-CN-([A-Z]{3})-MO-(\d{4})', model)
    disc = m.group(3) if m else '?'
    code = f'{m.group(1)}-{m.group(2)}-{disc}-{m.group(4)}' if m else model
    net, comp = NET.get(disc, ('?', '?'))
    if disc == 'TEL': comp = TELOP.get(m.group(4), 'TEL')
    cats = ['Pipes', 'Pipe Fittings', 'Pipe Accessories', 'Flex Pipes', 'Conduits', 'Conduit Fittings', 'Structural Framing',
            'Electrical Equipment', 'Plumbing Fixtures', 'Lighting Fixtures', 'Generic Models', 'Specialty Equipment']
    cat = next((p for p in parts if p in cats), parts[1] if len(parts) > 1 else '')
    i = parts.index(cat) if cat in parts else 0
    fam = parts[i + 1] if len(parts) > i + 1 else ''
    typ = parts[i + 2] if len(parts) > i + 2 else ''
    txt = ' '.join(parts[i + 1:]).upper()
    if re.search(r'_EXC|EXC_|EXCAVATION|_FILL|_FIL_|FILL_|COMPACT-FILL|RELLENO|RECEBO', txt):
        kind = 'Zanja / relleno (no físico)'
    elif cat in ('Electrical Equipment', 'Plumbing Fixtures', 'Pipe Accessories') or \
            re.search(r'MANHOLE|SUMP|BOX|CAMARA|CÁMARA|POZO|VALVE|VAULT|CS27|T1[34]', txt):
        kind = 'Cámara / pozo / caja / válvula'
    elif cat == 'Lighting Fixtures':
        kind = 'Luminaria / poste'
    elif cat in ('Pipes', 'Pipe Fittings', 'Flex Pipes', 'Conduits', 'Conduit Fittings') or 'CONDUIT' in txt:
        kind = 'Tubería / ducto'
    else:
        kind = f'Otro ({cat})'
    return code, disc, FAM.get(disc, disc), net, comp, cat, fam, typ, kind

def estado(v):
    v = str(v)
    if v.startswith('Existing-Mantener'): return 'Existente – mantener'
    if v.startswith('Existing'): return 'Existente – sin acción definida'
    if v.startswith('Remove'): return 'Existente – retirar'
    if v.startswith('Relocate'): return 'Existente – trasladar'
    if v.startswith('New'): return 'Proyectada'
    if re.match(r'Rebuild|Augment|Relever|Remodel', v): return 'Existente – intervenir'
    return 'Sin estado en modelo'

d = pd.read_pickle(PKL)
# href de la imagen por guid
href = {}
for _, r in etree.iterparse(XML, events=('end',), tag='clashresult', huge_tree=True):
    href[r.get('guid')] = (r.get('href') or '').replace('\\', '/').split('/')[-1]; r.clear()
d['imagen'] = d.guid.map(href)

cols = ['modelo', 'disc', 'familia_red', 'red', 'empresa', 'categoria', 'familia', 'tipo', 'objeto']
for k in '12':
    r = [obj(a, b) for a, b in zip(d['m' + k], d['p' + k])]
    for j, c in enumerate(cols): d[c + k] = [x[j] for x in r]
    sv = d.get(f'Element_status-Estado_del_elemento|{k}', pd.Series('', index=d.index)).fillna('')
    d['estado_valor' + k] = sv
    d['estado' + k] = sv.map(estado)
    dia = d.get(f'Diameter|{k}', pd.Series('', index=d.index)).fillna('').astype(str)
    d['diametro_m' + k] = pd.to_numeric(dia.str.replace(' m', '', regex=False), errors='coerce')
    d['elemento' + k] = d.get(f'Element_name-Nombre_del_elemento|{k}', pd.Series('', index=d.index)).fillna('')
    d['elemento' + k] = d['elemento' + k].where(d['elemento' + k] != '', d['familia' + k])
    d['codigo' + k] = d.get(f'Element_code-Codigo_del_elemento|{k}', pd.Series('', index=d.index)).fillna('')
    i1 = d.get(f'Interference_Number-Numero_de_interferencia|{k}', pd.Series('', index=d.index)).fillna('').astype(str)
    i2 = d.get(f'Interference_number-Numero_de_interferencia|{k}', pd.Series('', index=d.index)).fillna('').astype(str)
    d['interf_AT13_' + k] = i1.where(i1 != '', i2)

def grupo(t):
    if t.startswith('S'): return 'SECUENCIA'
    if t.startswith('DB'): return 'PRO_vs_PRO'
    return 'EXI_vs_PRO'
d['grupo'] = d.test.map(grupo)
d['tipo_prueba'] = np.where(d.ttype == 'clearance', 'Separación 0,30 m', 'Choque físico')
d['penetracion_m'] = np.where(d.ttype == 'clearance', np.nan, -d.dist)
d['separacion_m'] = np.where(d.ttype == 'clearance', d.dist, np.nan)

# ---------- depuración documentada ----------
d['excluido'] = ''
nofis = (d.objeto1 == 'Zanja / relleno (no físico)') | (d.objeto2 == 'Zanja / relleno (no físico)')
d.loc[nofis, 'excluido'] = 'Zanja/relleno modelado como sólido (no es red)'
sep_dup = d.test.isin(['DB11_GASSEP_ALC', 'DB12_GASSEP_ACU', 'DB13_GASSEP_ELM', 'DB14_GASSEP_TEL']) & (d.dist <= -0.010) & (d.excluido == '')
d.loc[sep_dup, 'excluido'] = 'Duplicado: choque físico ya reportado en DB03/DB06/DB08/DB10'
s6 = (d.test == 'S06_CRUZADA') & (d.familia_red1 == d.familia_red2) & (d.excluido == '')
d.loc[s6, 'excluido'] = 'Duplicado: misma disciplina ya reportada en S01–S05'
CONN = {'Pipe Fittings', 'Pipe Accessories', 'Plumbing Fixtures', 'Electrical Equipment', 'Lighting Fixtures',
        'Specialty Equipment', 'Conduit Fittings'}
LIN = {'Pipes', 'Conduits', 'Flex Pipes', 'Structural Framing'}
c1, c2 = d.categoria1, d.categoria2
conx = (d.grupo == 'EXI_vs_PRO') & (d.familia_red1 == d.familia_red2) &        ((c1.isin(CONN) & c2.isin(LIN)) | (c1.isin(LIN) & c2.isin(CONN))) & (d.excluido == '')
d.loc[conx, 'excluido'] = 'Probable conexión de diseño: tubería/ducto que llega a accesorio, cámara, pozo o luminaria de la misma red'
emp = (d.grupo != 'PRO_vs_PRO') & (d.familia_red1 == d.familia_red2) & (d.ttype != 'clearance') & \
      (d.penetracion_m < TOL_MODELADO) & (d.objeto1 == 'Tubería / ducto') & (d.objeto2 == 'Tubería / ducto') & \
      (d.diametro_m1.round(3) == d.diametro_m2.round(3)) & (d.excluido == '')
d.loc[emp, 'excluido'] = 'Posible empalme (misma red, mismo diámetro, penetración < 2 cm)'

# ---------- severidad ----------
def sev(r):
    if r.excluido: return 'Excluido', r.excluido
    objs = (r.objeto1, r.objeto2); reds = (r.familia_red1, r.familia_red2)
    d1, d2 = r.diametro_m1, r.diametro_m2
    estructura = any(o.startswith('Cámara') for o in objs)
    if r.ttype == 'clearance':
        if r.dist < 0: return 'Alta', 'Contacto con red de gas (NTC 3728)'
        return 'Media', 'Separación con red de gas < 0,30 m (NTC 3728)'
    p = r.penetracion_m
    if r.grupo == 'SECUENCIA':
        if p < TOL_MODELADO: return 'Baja', 'Penetración < 2 cm (tolerancia de modelado)'
        if 'GAS' in reds: return 'Alta', 'Red de gas que sale ocupa el espacio de la proyectada'
        if estructura: return 'Alta', 'Cámara/pozo/caja a retirar o trasladar ocupa el espacio de la proyectada'
        if (r.familia_red1 in ('ALC', 'ACU')) and (d1 >= DIAM_MATRIZ): return 'Alta', 'Posible red matriz (≥ 12") a retirar en servicio'
        return 'Media', 'Requiere provisional/by-pass si la red sigue en servicio'
    if p < TOL_MODELADO: return 'Baja', 'Penetración < 2 cm (tolerancia de modelado)'
    if r.grupo == 'EXI_vs_PRO' and r.objeto1.startswith('Cámara') and r.objeto2.startswith('Cámara'):
        return 'Media', 'Estructura proyectada sobre estructura existente que se mantiene: verificar en plano si es reemplazo'
    if 'ALC' in reds: return 'Alta', 'Involucra alcantarillado por gravedad (no admite cambio de cota)'
    if estructura: return 'Alta', 'Involucra cámara/pozo/caja/válvula (no se desvía en obra)'
    if 'GAS' in reds: return 'Alta', 'Contacto físico con red de gas'
    if (d1 >= DIAM_RIGIDO) and (d2 >= DIAM_RIGIDO) and (p >= PEN_ALTA): return 'Alta', 'Redes ≥ 6" con penetración ≥ 5 cm'
    if (d1 >= DIAM_RIGIDO) or (d2 >= DIAM_RIGIDO): return 'Media', 'Una red ≥ 6" contra otra red'
    if 'ACU' in reds and p >= PEN_ALTA: return 'Media', 'Acueducto con penetración ≥ 5 cm'
    return 'Baja', 'Ductos/tuberías flexibles < 6": resoluble en obra'
r = d.apply(sev, axis=1)
d['severidad'] = [x[0] for x in r]; d['criterio_severidad'] = [x[1] for x in r]
d['nivel'] = d.severidad.map({'Alta': 'N1 – Reclamo', 'Media': 'N2 – Reclamo con soporte', 'Baja': 'N3 – Anexo (resoluble en obra)'}).fillna('—')
d['par'] = d.familia_red1 + ' vs ' + d.familia_red2

# ---------- agrupación en puntos (1 m, por prueba) ----------
ORD = {'Alta': 0, 'Media': 1, 'Baja': 2, 'Excluido': 3}
d['punto'] = ''
for t, gg in d[d.excluido == ''].groupby('test'):
    X = gg[['x', 'y', 'z']].values; n = len(X)
    pr = cKDTree(X).query_pairs(1.0, output_type='ndarray')
    lab = connected_components(coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(n, n)), directed=False)[1] if len(pr) else np.arange(n)
    d.loc[gg.index, 'punto'] = [f'{t.split("_")[0]}-P{l + 1:04d}' for l in lab]
d['_o'] = d.severidad.map(ORD)
d['_p'] = d.penetracion_m.fillna(-d.separacion_m)
v = d[d.punto != ''].sort_values(['punto', '_o', '_p'], ascending=[True, True, False])
agg = v.groupby('punto').agg(n_choques=('guid', 'size'), max_pen_m=('penetracion_m', 'max'), min_sep_m=('separacion_m', 'min'),
                              guids=('guid', lambda s: ' | '.join(s))).reset_index()
pts = v.drop_duplicates('punto').merge(agg, on='punto')
# renumerar puntos por UE y grupo, de sur a norte
pts = pts.sort_values(['grupo', 'UE', 'abscisa_m']).reset_index(drop=True)
pts['id_punto'] = pts.groupby(['grupo', 'UE']).cumcount().add(1)
pref = {'EXI_vs_PRO': 'EP', 'PRO_vs_PRO': 'PP', 'SECUENCIA': 'SQ'}
pts['id_punto'] = [f'UE{u}-{pref[g]}-{i:03d}' for u, g, i in zip(pts.UE, pts.grupo, pts.id_punto)]
d = d.merge(pts[['punto', 'id_punto']], on='punto', how='left')
d.drop(columns=['_o', '_p']).to_pickle('demanda_choques.pkl'); pts.drop(columns=['_o', '_p']).to_pickle('demanda_puntos.pkl')

pd.set_option('display.width', 200)
print('choques', len(d), 'excluidos:'); print(d.excluido.value_counts())
print(pd.crosstab(d.test, d.severidad, margins=True))
print('PUNTOS'); print(pd.crosstab([pts.grupo, pts.UE], pts.severidad, margins=True))
print(pts.criterio_severidad.value_counts())
