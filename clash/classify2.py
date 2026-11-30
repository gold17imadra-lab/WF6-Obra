import pandas as pd, re, numpy as np
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
src=open('classify.py').read()
exec(src[src.index('NET='):src.index("cols=['code'")])   # reutiliza NET, TELOP, obj()
d=pd.read_csv('clashes_raw_v02.csv',dtype=str).fillna('')
for c in ['x','y','z','dist']: d[c]=d[c].astype(float)
def g(k,p): return d.get(f'{p}|{k}',pd.Series(['']*len(d)))
def estado_param(v,v2):
    v=v.strip()
    if v.startswith('Existing-Mantener'): return 'Existente – mantener'
    if v.startswith('Existing - Existente') or v.upper() in('EXISTENTE',) : return 'Existente – sin acción definida'
    if v.startswith('Remove'): return 'Existente – retirar'
    if v.startswith('Relocate'): return 'Existente – trasladar'
    if v.startswith('New'): return 'Proyectada'
    if re.match(r'Rebuild|Augment|Relever',v): return 'Existente – intervenir'
    if v2=='NEW': return 'Proyectada'
    if v2=='EXISTING': return 'Existente – sin acción definida'
    return ''
cols=['code','disc','red','empresa','grupo','categoria','familia','tipo','objeto','estado_nombre']
for k in '12':
    r=[obj(a,b,'') for a,b in zip(d['m'+k],d['p'+k])]
    for j,c in enumerate(cols): d[c+k]=[x[j] for x in r]
    d['estado_param'+k]=[estado_param(a,b) for a,b in zip(g(k,'Element_status-Estado_del_elemento'),g(k,'Element Status'))]
    d['estado_valor'+k]=g(k,'Element_status-Estado_del_elemento').where(g(k,'Element_status-Estado_del_elemento')!='',g(k,'Element Status'))
    nm={'Existente':'Existente – sin acción definida','Proyectada':'Proyectada','A retirar':'Existente – retirar'}
    def fin(row):
        if row['disc'+k] in('URP','PAV'): return ('Superficie (vías/EP)','N/A')
        if row['estado_param'+k]: return (row['estado_param'+k],'Parámetro Element_status')
        if row['estado_nombre'+k] in nm: return (nm[row['estado_nombre'+k]],'Nomenclatura (-E/-N/-R)')
        return ('Sin estado en modelo','—')
    r=d.apply(fin,axis=1); d['estado'+k]=[x[0] for x in r]; d['fuente_estado'+k]=[x[1] for x in r]
    d['elemento'+k]=g(k,'Element_name-Nombre_del_elemento').where(g(k,'Element_name-Nombre_del_elemento')!='',d['familia'+k])
    d['codigo'+k]=g(k,'Element_code-Codigo_del_elemento')
    dia=g(k,'Diameter').where(g(k,'Diameter')!='',g(k,'DIAMETER'))
    d['diametro_m'+k]=pd.to_numeric(dia.str.replace(' m','',regex=False),errors='coerce')
    mat=g(k,'Material').str.extract(r'Material "([^"]+)"')[0].fillna('')
    d['material'+k]=g(k,'Material_name-Nombre_material').where(g(k,'Material_name-Nombre_material')!='',mat).str.split('-').str[-1].str.strip()
    d['fase'+k]=g(k,'CN_NetworkPhase-FaseRedes')
    d['contratista'+k]=g(k,'CN_ConstructionContractor-ContratistaConstruccion')
    d['condicion'+k]=g(k,'Element_condition-Condicion_del_elemento').str.split('-').str[-1]
    i1=g(k,'Interference_Number-Numero_de_interferencia'); i2=g(k,'Interference_number-Numero_de_interferencia')
    d['interf_AT13'+k]=i1.where(i1!='',i2).str.split('-').str[0].str.strip()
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
def origen(row):
    if not row.clasificacion.startswith('Real'): return 'N/A'
    es=[e for e in (row.estado1,row.estado2) if e!='Superficie (vías/EP)']
    if any(e=='Sin estado en modelo' for e in es): return 'No concluyente: elemento sin estado en el modelo'
    pry=[e=='Proyectada' for e in es]; inter=[e=='Existente – intervenir' for e in es]
    if len(es)==1:   # red vs superficie (pruebas 16/17)
        e=es[0]
        if e=='Proyectada': return 'Diseño: red proyectada con recubrimiento insuficiente'
        if e=='Existente – intervenir': return 'Diseño: red existente intervenida por el proyecto'
        return 'Red existente que permanece bajo el nuevo pavimento/andén'
    if all(pry): return 'Diseño vs diseño: incompatibilidad entre redes proyectadas'
    if any(pry): return 'Diseño vs existente: red proyectada choca con red que permanece'
    if any(inter): return 'Diseño vs existente: red intervenida choca con red que permanece'
    return 'Condición existente: dos redes existentes que se mantienen'
d['origen']=d.apply(origen,axis=1)
def sev(row):
    if not row.clasificacion.startswith('Real'): return 'N/A'
    if row.ttype=='clearance': return 'Alta' if row.dist<0.10 else ('Media' if row.dist<0.20 else 'Baja')
    p=-row.dist; return 'Alta' if p>=0.10 else ('Media' if p>=0.02 else 'Baja')
d['severidad']=d.apply(sev,axis=1)
d['par']=d.red1+' vs '+d.red2
d['punto']=''
for t,gg in d.groupby('test'):
    X=gg[['x','y','z']].values; pr=cKDTree(X).query_pairs(1.0,output_type='ndarray'); n=len(X)
    lab=connected_components(coo_matrix((np.ones(len(pr)),(pr[:,0],pr[:,1])),shape=(n,n)),directed=False)[1] if len(pr) else np.arange(n)
    d.loc[gg.index,'punto']=[f"{t.split('.')[0]}-P{l+1:05d}" for l in lab]
d.to_pickle('clashes_v02.pkl')
print(d.clasificacion.value_counts()); print(d[d.clasificacion.str.startswith('Real')].origen.value_counts())
for k in '12': print(d.groupby(['estado'+k,'fuente_estado'+k]).size())
