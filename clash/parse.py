from lxml import etree
import csv,re
rows=[]
ctx=etree.iterparse('xml/WF6_CLASH_V01.xml',events=('end',),tag='clashtest')
for _,t in ctx:
    test=t.get('name'); ttype=t.get('test_type'); tol=t.get('tolerance')
    for r in t.iter('clashresult'):
        p=r.find('clashpoint/pos3f')
        objs=[]
        for o in r.findall('clashobjects/clashobject'):
            eid=o.findtext('objectattribute/value')
            path=[n.text or '' for n in o.findall('pathlink/node')]
            tags={s.findtext('name'):s.findtext('value') for s in o.findall('smarttags/smarttag')}
            objs.append((eid,path,tags))
        def f(i,k):
            if i>=len(objs): return ''
            eid,path,tags=objs[i]
            model=next((x for x in path if x.startswith('L1T1')),'')
            if k=='model': return model
            if k=='path': return ' > '.join(path[path.index(model)+1:] if model in path else path)
            if k=='name': return tags.get('Elemento Nombre','')
            if k=='id': return eid
        rows.append(dict(test=test,ttype=ttype,tol=tol,name=r.get('name'),guid=r.get('guid'),dist=r.get('distance'),
            x=p.get('x'),y=p.get('y'),z=p.get('z'),grid=r.findtext('gridlocation'),
            m1=f(0,'model'),p1=f(0,'path'),n1=f(0,'name'),id1=f(0,'id'),
            m2=f(1,'model'),p2=f(1,'path'),n2=f(1,'name'),id2=f(1,'id')))
    t.clear()
with open('clashes_raw.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print(len(rows))
