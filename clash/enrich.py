import pandas as pd,numpy as np
p=pd.read_pickle('puntos.pkl')
JER={'Alcantarillado':1,'Acueducto':2,'Gas natural':3,'Energía':4,'Alumbrado público':5,'Telecomunicaciones':6,'Pavimento':0,'Urbanismo / espacio público':0}
def alt(r):
    c=r.clasificacion; o=r.origen
    a,b=(r.red1,r.red2) if JER.get(r.red1,9)<=JER.get(r.red2,9) else (r.red2,r.red1)
    if c.startswith('Real: separación') or c.startswith('Real: contacto gas'):
        return ('Garantizar separación ≥0,30 m a la red de gas (NTC 3728): ajustar cota o trazado del ducto/red que cruza; si no es viable, protección mecánica (placa o encamisado) concertada con Vanti.','Vanti + empresa de la otra red')
    if c.startswith('Real: recubrimiento'):
        return ('Verificar recubrimiento mínimo bajo la estructura de pavimento/andén; profundizar la red o proteger con losa/concreto pobre según norma de la empresa.','Diseñador de la red + Termotécnica (vías/EP)')
    if o.startswith('No concluyente'):
        return ('Elemento sin estado en el modelo (Calle 72): confirmar con el modelador si es existente o proyectado antes de definir solución; apique de verificación.','ML1 / modelador BIM')
    if o.startswith('Condición existente'):
        return ('Condición actual, no generada por el proyecto. Confirmar en apique y registrar en acta; sin ajuste de diseño salvo que la obra la afecte.','Empresa de servicios + interventoría')
    mover=b if JER.get(a,9)<JER.get(b,9) else 'red de menor jerarquía'
    if o.startswith('Diseño vs diseño'):
        return (f'Incompatibilidad entre diseños: prevalece {a} (gravedad/mayor jerarquía); ajustar cota o trazado de {mover}. Requiere ajuste del diseñador y no objeción.','Diseñador (ML1) + empresas')
    return (f'Red proyectada/intervenida contra red que permanece: confirmar posición real con apique; ajustar cota o trazado de la red proyectada ({mover}) o prever pase/protección.','Diseñador (ML1) + empresa propietaria')
r=p.apply(alt,axis=1); p['alternativa_preliminar']=[x[0] for x in r]; p['responsable_sugerido']=[x[1] for x in r]
exist=p.estado1.str.startswith('Existente')|p.estado2.str.startswith('Existente')|p.origen.str.startswith('No concluyente')
p['apique_recomendado']=np.where((p.sev=='Alta')&exist,'Sí – prioritario',np.where(exist,'Sí','No (diseño vs diseño)'))
p['prof_txt']=np.where(p.prof_aprox_m.between(0,8),p.prof_aprox_m.round(2).astype(str),'No estimable')
p.to_pickle('puntos.pkl')
print(p.apique_recomendado.value_counts()); print(p.responsable_sugerido.value_counts())
