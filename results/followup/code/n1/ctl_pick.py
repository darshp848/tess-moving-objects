"""Known distant objects of V 21 to 21.8 nearest to the N1 place on 7 Jan 2020 and 14 Jan 2022 (MPCORB, two-body from its epoch; for choosing a control only)."""
import gzip, sys, numpy as np
sys.path.insert(0,'/home/user/tess-moving-objects'); sys.path.insert(0,'/home/user/tess-moving-objects/tools/b')
from search import known; import archives as A
f=sys.argv[1]; D='0123456789ABCDEFGHIJKLMNOPQRSTUV'; J=lambda s:(np.datetime64(s)-np.datetime64('2000-01-01')).astype(int)+2451544.5; R=[]
for l in gzip.open(f,'rt',encoding='latin1'):
    if len(l)<200: continue
    try: H,G,M,w,O,i,e,a=[float(l[p:q]) for p,q in ((8,13),(14,19),(26,35),(37,46),(48,57),(59,68),(70,79),(92,103))]
    except ValueError: continue
    if a*(1-e)<7 or a>200: continue
    ep=J(f"{ {'I':18,'J':19,'K':20}[l[20]]}{l[21:23]}-{D.index(l[23]):02}-{D.index(l[24]):02}"); R.append((l[166:194].strip(),l[105],H,G,dict(epoch=ep-2400000.5,a=a,e=e,i=i,node=O,peri=w,M=M)))
print(len(R))
for mj,ra0,de0 in ((58855.2,104.90,48.72),(59593.,127.71,46.35)):
    c=[]; u=known.sky2unit(ra0,de0).ravel(); s=A.earth(mj)[0]
    for n,U,H,G,el in R:
        ra,de,d=[float(v[0]) for v in A.ephem(el,mj)]; r=np.linalg.norm(A.helio(el,mj)[0]); V=H+5*np.log10(r*d)+.1
        if 20.8<V<21.9: c.append((round(float(np.degrees(np.arccos(known.sky2unit(ra,de).ravel()@u))),1),n,U,round(V,2),round(r,1),round(ra,3),round(de,3)))
    print(mj,*sorted(c)[:7],sep='\n ')
