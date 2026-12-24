"""fetch many byte ranges of one file: multipart range request when the CDN edge has the file, else merged spans"""
import sys;sys.path.insert(0,'code')
from pqpage import *
def spans(u,R,gap):
    R=sorted(R);G=[[R[0]]]
    for r in R[1:]:
        if r[0]-G[-1][-1][1]<gap:G[-1].append(r)
        else:G.append([r])
    o={}
    for g in G:
        a,b=g[0][0],max(x[1] for x in g);d=get(u,a,b)
        for x in g:o[x]=d[x[0]-a:x[1]-a]
    return o
ST=dict(multi=0,span=0,bytes=0)
def many(u,R,size,gap=5_000_000):
    R=sorted(set((a,min(b,size)) for a,b in R));o={}
    for k in range(0,len(R),150):
        c=R[k:k+150];ok=False
        if len(c)>2:
            try:
                r=ses().get(u,headers={'Range':'bytes='+','.join(f'{a}-{b-1}' for a,b in c)},timeout=(15,90));ct=r.headers.get('Content-Type','')
                if r.status_code==206 and 'multipart' in ct:
                    d=r.content;bd=('--'+ct.split('boundary=')[1]).encode();p=0;got={}
                    for _ in c:
                        i=d.index(bd,p);h=d.index(b'\r\n\r\n',i)+4;m=re.search(rb'bytes (\d+)-(\d+)/',d[i:h]);a,b=int(m[1]),int(m[2])+1
                        got[(a,b)]=d[h:h+b-a];p=h+b-a
                    ok=all(x in got and len(got[x])==x[1]-x[0] for x in c)
                    if ok:o.update(got);ST['multi']+=1
            except (requests.RequestException,ValueError,TypeError):pass
        if not ok:o.update(spans(u,c,gap));ST['span']+=1
    return o
