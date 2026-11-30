import ezdxf,pickle,time,collections
t=time.time()
doc=ezdxf.readfile('/mnt/user-data/uploads/PLano_Base.dxf')
print('loaded',time.time()-t)
out={}
for bn in ['UE_WF6','XREF_ABS']:
    b=doc.blocks[bn]; c=collections.Counter((e.dxftype(),e.dxf.layer) for e in b)
    print(bn,c.most_common(40))
ms=doc.modelspace()
for e in ms: print(e.dxftype(),e.dxf.name,e.dxf.insert,e.dxf.xscale,e.dxf.rotation)
# dump UE_WF6
ue=[]
for e in doc.blocks['UE_WF6']:
    d=dict(t=e.dxftype(),l=e.dxf.layer)
    if e.dxftype() in('TEXT','MTEXT'): d['txt']=e.plain_text() if e.dxftype()=='MTEXT' else e.dxf.text; d['p']=tuple(e.dxf.insert)[:2]
    elif e.dxftype()=='LWPOLYLINE': d['pts']=[tuple(p[:2]) for p in e.get_points()]; d['closed']=e.closed
    elif e.dxftype()=='LINE': d['pts']=[tuple(e.dxf.start)[:2],tuple(e.dxf.end)[:2]]
    elif e.dxftype()=='INSERT':
        d['name']=e.dxf.name; d['p']=tuple(e.dxf.insert)[:2]; d['att']={a.dxf.tag:a.dxf.text for a in e.attribs}
    elif e.dxftype()=='HATCH':
        try: d['pts']=[tuple(v[:2]) for v in e.paths[0].vertices] if hasattr(e.paths[0],'vertices') else []
        except Exception: pass
    ue.append(d)
out['UE']=ue
ab=[]
for e in doc.blocks['XREF_ABS']:
    d=dict(t=e.dxftype(),l=e.dxf.layer)
    if e.dxftype()=='MTEXT': d['txt']=e.plain_text(); d['p']=tuple(e.dxf.insert)[:2]
    elif e.dxftype()=='TEXT': d['txt']=e.dxf.text; d['p']=tuple(e.dxf.insert)[:2]
    elif e.dxftype()=='LWPOLYLINE': d['pts']=[tuple(p[:2]) for p in e.get_points()]
    elif e.dxftype()=='INSERT': d['name']=e.dxf.name; d['p']=tuple(e.dxf.insert)[:2]; d['rot']=e.dxf.rotation; d['att']={a.dxf.tag:a.dxf.text for a in e.attribs}
    elif e.dxftype()=='LINE': d['pts']=[tuple(e.dxf.start)[:2],tuple(e.dxf.end)[:2]]
    ab.append(d)
out['ABS']=ab
# nested blocks in ABS inserts: get content of first referenced block
names=collections.Counter(d.get('name') for d in ab if d['t']=='INSERT')
print(names.most_common(10))
for n,_ in names.most_common(3):
    print(n,[(e.dxftype(),e.dxf.layer, getattr(e.dxf,'text',None)) for e in doc.blocks[n]][:10])
# street names
nom=[]
for b in doc.blocks:
    if 'PAV-TI-0027' in b.name or b.name.startswith('Nomenclatura'):
        for e in b:
            if e.dxftype() in('TEXT','MTEXT') and 'NOMENCLATURA_VIAL' in e.dxf.layer:
                nom.append((e.plain_text() if e.dxftype()=='MTEXT' else e.dxf.text, tuple(e.dxf.insert)[:2], b.name))
out['NOM']=nom
print(len(nom),nom[:10])
pickle.dump(out,open('dxf/extract.pkl','wb'))
