import pickle,re,glob,openpyxl,numpy as np,pandas as pd
exec(open('geo.py').read())
pil=pickle.load(open('dxf/pilas.pkl','rb'))
P={a['00_ELE_ID'].strip():np.array(p) for n,p,a in pil if '00_ELE_ID' in a}
zone={k:v for k,v in P.items() if 103800<v[1]<108000 and v[0]>100900}
st={k:station(v)[0][0] for k,v in zone.items()}
pst=pd.Series(st).sort_values(); pst.to_csv('pilas_estacion.csv')
print(len(pst)); print(pst.head(3).round(0).to_dict(), pst.tail(3).round(0).to_dict())
def norm(p):
    p=p.upper().replace('_','-').replace(' ','')
    return p
base='/mnt/user-data/uploads/Oficio Termotecnica/INFORME DE INTERFERENCIAS-20261126T133840Z-1-001/INFORME DE INTERFERENCIAS/'
rows=[]
for f in sorted(glob.glob(base+'UE_*/*/*.xlsx')):
    if '~$' in f: continue
    ue=int(re.search(r'UE_(\d{3})',f).group(1)); fn=f.split('/')[-1]
    ws=openpyxl.load_workbook(f,data_only=True).worksheets[0]
    hdr=None
    for r in ws.iter_rows(values_only=True):
        cells=['' if x is None else str(x).strip() for x in r]
        if hdr is None:
            if any(c.lower().startswith('pila') for c in cells): hdr=[c.lower() for c in cells]
            continue
        d=dict(zip(hdr,cells))
        pila=next((v for k,v in d.items() if k.startswith('pila')),'')
        if not pila: continue
        get=lambda *keys: next((v for k,v in d.items() for kk in keys if k.startswith(kk) and v),'')
        rows.append(dict(UE=ue,archivo=fn,pila_txt=pila,abscisa_txt=get('abscisa'),
            redes=get('redes','tipo','localiz'),descripcion=get('descripción','afectación','descripcion'),
            nivel=get('nivel').upper().strip() or 'SIN ASIGNAR',estado=get('estado','pendiente')))
t=pd.DataFrame(rows)
def rng(p):
    ids=re.findall(r'[SE]\d{2}\s*[-_]\s*\d+',p.upper())
    ids=[re.sub(r'\s','',i).replace('_','-') for i in ids]
    s=[st[i] for i in ids if i in st]
    return (min(s),max(s),','.join(ids)) if s else (np.nan,np.nan,','.join(ids))
r=[rng(p) for p in t.pila_txt]; t['st_ini']=[x[0] for x in r]; t['st_fin']=[x[1] for x in r]; t['pilas']=[x[2] for x in r]
def kab(s):
    m=re.search(r'(\d{1,3})\s*\+\s*(\d{3})',s); return int(m.group(1))*1000+int(m.group(2)) if m else np.nan
t['abs_txt_m']=t.abscisa_txt.map(kab)
t['abs_pila_m']=(t.st_ini+t.st_fin)/2
t['dif_abs_m']=t.abs_txt_m-t.abs_pila_m
ue=pd.read_csv('UE_BRT_MIXTOS_WF6.csv').set_index('UE_MIXTOS')
t['abs_pila_en_UE']=[ (ue.loc[u,'Abs_inicio_m']-30<=s<=ue.loc[u,'Abs_fin_m']+30) if s==s else None for u,s in zip(t.UE,t.abs_pila_m)]
t['abs_txt_en_UE']=[ (ue.loc[u,'Abs_inicio_m']-30<=s<=ue.loc[u,'Abs_fin_m']+30) if s==s else None for u,s in zip(t.UE,t.abs_txt_m)]
t.to_pickle('termo_registros.pkl')
print(len(t)); print(t.groupby(['UE','archivo']).size())
print(t.nivel.value_counts())
print('sin pila ubicada',t.st_ini.isna().sum()); print(t[t.st_ini.isna()][['UE','pila_txt']].to_string())
print(t.groupby('UE')[['abs_pila_en_UE','abs_txt_en_UE']].agg(lambda s:f'{(s==True).sum()}/{len(s)}'))
print(t[['UE','pila_txt','abscisa_txt','abs_pila_m','dif_abs_m']].round(0).to_string())
