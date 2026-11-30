import pandas as pd, re, numpy as np
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
d=pd.read_csv('clashes_raw.csv',dtype=str)
for c in ['x','y','z','dist']: d[c]=d[c].astype(float)

NET={'ALC':('Alcantarillado','EAAB','Húmeda'),'ACU':('Acueducto','EAAB','Húmeda'),
     'ELM':('Energía','Enel','Seca'),'TEL':('Telecomunicaciones','ETB / Movistar / Tigo','Seca'),
     'GAS':('Gas natural','Vanti','Seca'),'HID':('Gas natural','Vanti','Seca'),'ALP':('Alumbrado público','Enel (AP)','Seca'),
     'PAV':('Pavimento','Termotécnica (vías)','Vías'),'URP':('Urbanismo / espacio público','Termotécnica (EP)','Urbanismo')}
TELOP={'0001':'ETB','0002':'Movistar','0003':'Tigo'}
def obj(model,path,name):
    model=str(model); path=str(path)
    parts=path.split(' > ')
    if 'BIM-MO' in model:
        model=parts[0]; parts=parts[1:]
    m=re.search(r'L1T1-(\d{4})-(\d{3})-CON-CN-([A-Z]{3})-MO-(\d{4})',model)
    disc=m.group(3) if m else ''
    code=f'{m.group(1)}-{m.group(2)}-{disc}-{m.group(4)}' if m else model
    net,comp,grp=NET.get(disc,('?','?','?'))
    if disc=='TEL': comp=TELOP.get(m.group(4),'TEL')
    # categoria: primer nodo conocido
    cats=['Pipes','Pipe Fittings','Pipe Accessories','Flex Pipes','Conduits','Conduit Fittings','Structural Framing','Electrical Equipment',
          'Plumbing Fixtures','Lighting Fixtures','Floors','Topography','Walls','Furniture','Generic Models','Specialty Equipment','Structural Columns','Site']
    cat=next((p for p in parts if p in cats),parts[1] if len(parts)>1 else '')
    i=parts.index(cat) if cat in parts else 0
    fam=parts[i+1] if len(parts)>i+1 else ''
    typ=parts[i+2] if len(parts)>i+2 else ''
    txt=' '.join(parts[i+1:]).upper()
    # tipo de objeto
    if re.search(r'_EXC|EXC_|EXCAVATION|_FILL|_FIL_|FILL_|COMPACT-FILL|RELLENO|RECEBO',txt) and disc not in('URP','PAV'):
        kind='Zanja / relleno (no físico)'
    elif disc in('URP','PAV'):
        kind={'Floors':'Capa de piso / andén','Topography':'Superficie de terreno','Walls':'Sardinel / muro','Furniture':'Mobiliario',
              'Structural Framing':'Sardinel / viga'}.get(cat,'Elemento urbanismo')
        if disc=='PAV': kind='Estructura de pavimento'
    elif cat in('Electrical Equipment','Plumbing Fixtures','Pipe Accessories'): kind='Cámara / pozo / caja'
    elif cat=='Lighting Fixtures': kind='Luminaria / poste'
    elif cat in('Pipes','Pipe Fittings','Flex Pipes','Conduits','Conduit Fittings') or 'CONDUIT' in txt: kind='Tubería / ducto'
    else: kind='Otro ('+cat+')'
    # estado por nomenclatura
    st=''
    for tok in [fam,typ]+parts[i+3:]:
        t=str(tok).upper()
        if re.search(r'EXIST',t) or re.search(r'[-_]E$',t): st='Existente'; break
        if re.search(r'PROJECT|PROYECT|\bNEW\b|NUEVO',t) or re.search(r'[-_]N$',t): st='Proyectada'; break
        if re.search(r'[-_]R$',t): st='A retirar'; break
    if not st and disc not in('URP','PAV'):
        st='Sin estado (Calle 72)' if '-541-' in code else 'Sin dato en nombre'
    return code,disc,net,comp,grp,cat,fam,typ,kind,st
cols=['code','disc','red','empresa','grupo','categoria','familia','tipo','objeto','estado']
for k in '12':
    r=[obj(a,b,c) for a,b,c in zip(d['m'+k],d['p'+k],d['n'+k])]
    for j,c in enumerate(cols): d[c+k]=[x[j] for x in r]
# clasificación del choque
def clasif(row):
    o1,o2=row.objeto1,row.objeto2; t=row.test
    if 'no físico' in o1 or 'no físico' in o2: return 'Descartado: zanja/relleno modelado como sólido'
    if t.startswith('16') or t.startswith('17'):
        net = o1 if row.disc1 not in('URP','PAV') else o2
        if net in('Cámara / pozo / caja','Luminaria / poste'): return 'Esperado: elemento que llega a superficie'
        if net=='Tubería / ducto': return 'Real: recubrimiento insuficiente bajo vía/andén'
        return 'Revisar'
    if row.ttype=='clearance':
        return 'Real: separación < 0,30 m (NTC 3728)' if row.dist>=0 else 'Real: contacto gas-red'
    return 'Real: interferencia física'
d['clasificacion']=d.apply(clasif,axis=1)
def sev(row):
    c=row.clasificacion
    if not c.startswith('Real'): return 'N/A'
    if row.ttype=='clearance':
        return 'Alta' if row.dist<0.10 else ('Media' if row.dist<0.20 else 'Baja')
    p=-row.dist
    return 'Alta' if p>=0.10 else ('Media' if p>=0.02 else 'Baja')
d['severidad']=d.apply(sev,axis=1)
d['par']=d.red1+' vs '+d.red2
# agrupar en puntos de interferencia por prueba (radio 1 m)
d['punto']=''
for t,g in d.groupby('test'):
    X=g[['x','y','z']].values
    tr=cKDTree(X); pr=tr.query_pairs(1.0,output_type='ndarray')
    n=len(X)
    if len(pr):
        A=coo_matrix((np.ones(len(pr)),(pr[:,0],pr[:,1])),shape=(n,n))
        _,lab=connected_components(A,directed=False)
    else: lab=np.arange(n)
    d.loc[g.index,'punto']=[f"{t.split('.')[0].replace('18','18')}-P{l+1:05d}" for l in lab]
d.to_pickle('clashes.pkl')
print(d.clasificacion.value_counts())
print(d.groupby('test').agg(choques=('guid','size'),puntos=('punto','nunique')))
for k in '12': print(d['estado'+k].value_counts())
print(d.objeto1.value_counts()); print(d.objeto2.value_counts())
