import re,glob,pandas as pd,os
rows=[]
for f in sorted(glob.glob('/mnt/user-data/uploads/04_IMAGENES/*.html')):
    test=os.path.basename(f)[:-5]
    h=open(f,encoding='utf-8',errors='ignore').read()
    for m in re.finditer(r'<tr class="contentRow">\s*<td[^>]*><a[^>]*href="([^"]+)"[^>]*>.*?</td>\s*<td[^>]*>([^<]+)</td>\s*<td[^>]*>[^<]*</td>\s*<td[^>]*>([^<]*)</td>.*?x:([\d.\-]+),\s*y:([\d.\-]+),\s*z:([\d.\-]+)',h,re.S):
        rows.append(dict(test=test,img=m.group(1).strip().replace('\\','/'),name=m.group(2).strip(),dist_h=float(m.group(3)),xh=float(m.group(4)),yh=float(m.group(5)),zh=float(m.group(6))))
m=pd.DataFrame(rows); print(m.groupby('test').size())
d=pd.read_pickle('clashes_v02_ue.pkl')
j=d[['test','name','x','y','z','dist']].merge(m,on=['test','name'],how='left')
ok=(abs(j.x-j.xh)<0.01)&(abs(j.y-j.yh)<0.01)&(abs(j.dist-j.dist_h)<0.002)
print('match nombre+coord:',ok.sum(),'/',len(j),' sin fila html:',j.img.isna().sum())
m.to_pickle('html_img_map.pkl')
