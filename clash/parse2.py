import sys,csv
from lxml import etree
src=sys.argv[1]; out=sys.argv[2]
rows=[]; tagnames=set()
for _,t in etree.iterparse(src,events=('end',),tag='clashtest',huge_tree=True):
    test=t.get('name'); ttype=t.get('test_type'); tol=t.get('tolerance')
    for r in t.iter('clashresult'):
        p=r.find('clashpoint/pos3f')
        row=dict(test=test,ttype=ttype,tol=tol,name=r.get('name'),guid=r.get('guid'),dist=r.get('distance'),
                 x=p.get('x'),y=p.get('y'),z=p.get('z'),grid=r.findtext('gridlocation'))
        for i,o in enumerate(r.findall('clashobjects/clashobject')[:2],1):
            path=[n.text or '' for n in o.findall('pathlink/node')]
            model=next((x for x in path if x.startswith('L1T1')),'')
            row[f'm{i}']=model
            row[f'p{i}']=' > '.join(path[path.index(model)+1:] if model in path else path)
            row[f'id{i}']=o.findtext('objectattribute/value')
            row[f'layer{i}']=o.findtext('layer')
            for s in o.findall('smarttags/smarttag'):
                n=(s.findtext('name') or '').replace('Element ','',1); tagnames.add(n)
                row[f'{n}|{i}']=(s.findtext('value') or '').strip()
        rows.append(row)
    t.clear()
cols=[]
for r in rows:
    for k in r:
        if k not in cols: cols.append(k)
with open(out,'w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=cols); w.writeheader(); w.writerows(rows)
print(len(rows)); print(sorted(tagnames))
