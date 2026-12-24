"""Public lists: SkyDex (clone of 24 December 2026), OrbitSift v6 (arXiv source with its position files), and the collected orbits in tools/d/supp.json.gz (branch survey-d).
(1) every pair of numbers in a table or text that lies within 0.02 deg of a path at any date 2000 to 2026 (the date is then looked at by hand); (2) like elements. Control: A6's tracklet place and a row planted in the text."""
import re,sys,json,gzip,tarfile,os,subprocess,numpy as np; from path import *; from multiprocessing import Pool; from scipy.spatial import cKDTree
W_=states(); PP={k:Path(*v,lo=2451540.5) for k,v in W_.items()}; T=np.arange(2451560,2461440,.5); U=[];I=[]
def uv(a,d): a,d=np.radians(a),np.radians(d); return np.c_[np.cos(d)*np.cos(a),np.cos(d)*np.sin(a),np.sin(d)]
for n,(k,p) in enumerate(PP.items()): a,d,_=p.geo(T); U.append(uv(a,d)); I.append(np.c_[np.full(len(T),n),T])
KT=cKDTree(np.vstack(U)); I=np.vstack(I); names=list(PP); EL={k:elements(PP[k].x,PP[k].t0) for k in PP}
num=re.compile(r'(?<![\w.])[-+]?\d{1,3}\.\d+'); sx=re.compile(r'(?<!\d)(\d\d)[ :h](\d\d)[ :m](\d\d(?:\.\d+)?)[s|,\s]*([+-])(\d\d)[ :d](\d\d)[ :m](\d\d(?:\.\d+)?)')
OUTER=re.compile(r'tno|centaur|kbo|kuiper|neptun|gct|dtn|orbit|itf|mover|outer|distant|sedn|trojan|minor|mpc|solar|astrometr|precover|archiv|planet-nine|p9c|nsc|orbitsift|control',re.I)
from datetime import date as DD
def dates(l):
    o=[]
    for m in re.finditer(r'(?<!\d)(20[0-2]\d)[- ]?([01]\d)[- ]?([0-3]\d)(\.\d+)?(?:[T ](\d\d):(\d\d))?',l):
        try: o.append(DD(int(m[1]),int(m[2]),int(m[3])).toordinal()+1721424.5+float(m[4] or 0)+(int(m[5])/24+int(m[6])/1440 if m[5] else 0))
        except ValueError: pass
    for m in re.finditer(r'(?<![\d.])(24[56]\d{4}\.\d+|[56]\d{4}\.\d+)',l): x=float(m[1]); o.append(x if x>1e6 else x+2400000.5)
    return [t for t in o if 2451560<t<2461440]
def scan(a):
    n,t=a; H=[];E=[]; L=t.split('\n')
    for l in L:
        if len(l)>200000: pass
        v=[float(x) for x in num.findall(l)]
        A=[];D=[]
        for j in (1,2,3):
            A+=v[:-j] if len(v)>j else []; D+=v[j:] if len(v)>j else []
        for m in sx.findall(l): A.append(15*(int(m[0])+int(m[1])/60+float(m[2])/3600)); D.append((-1 if m[3]=='-' else 1)*(int(m[4])+int(m[5])/60+float(m[6])/3600))
        if A:
            A,D=np.array(A),np.array(D); g=(A>=0)&(A<360)&(abs(D)<=90); A,D=A[g],D[g]
            if len(A):
                q,j=KT.query(uv(A,D),distance_upper_bound=.02/57.2958)
                z=np.where(np.isfinite(q))[0]; ds=dates(l) if len(z) else []
                for i in z:
                    k=names[int(I[j[i],0])]; best=min([(float(sep(A[i],D[i],*[c[0] for c in PP[k].geo(t)[:2]]))*3600,t) for t in ds[:200]],default=None)
                    if not (best and best[0]<200) and (best or not OUTER.search(n) or len(('%r'%A[i]).split('.')[-1])<4 or len(('%r'%D[i]).split('.')[-1])<4 or len(l)>5000): continue
                    H.append((round(best[0],1),best[1]) if best else None); H[-1]=(H[-1],)+((names[int(I[j[i],0])],round(q[i]*57.2958*3600,1),float(I[j[i],1]),A[i],D[i],n,l.strip()[:260]))
        if len(v)<60:
            for k,e in EL.items():
                if any(abs(x/e['a']-1)<.03 for x in v) and any(abs(x-e['e'])<.03 for x in v) and any(abs(x-e['i'])<.3 for x in v) and any(abs(x-e['node'])<3 for x in v): E.append((k,n,l.strip()[:260]))
    return len(L),H,E
def files():
    R='/home/user/macrogrants/skydex/'
    for f in subprocess.run(['git','-C',R,'ls-files','-z'],capture_output=True,text=True).stdout.split('\0'):
        if re.search(r'\.(csv|json|md|txt|psv|tsv|dat|obs|80col|mpc|ya?ml|xml|jsonl|ecsv|log)$',f,re.I) and not os.path.islink(R+f) and os.path.getsize(R+f)<15e6: yield 'skydex/'+f,open(R+f,encoding='utf-8',errors='replace').read()
    T_=tarfile.open(S+'dl/orbitsift/src.tgz')
    for m in T_.getmembers():
        if m.isfile() and re.search(r'\.(psv|csv|tex|json|txt|dat|md)$',m.name): yield 'orbitsift/'+m.name,T_.extractfile(m).read().decode('utf-8','replace')
    yield 'control/planted','x 2025-12-19 152.4366 19.3458 y\nA5like 47.6 0.066 30.86 267.0'
if __name__=='__main__':
    F=nl=0; H=[];E=[];src={}
    with Pool(2) as p:
        for (n,h,e),fn in zip(p.imap(scan,files(),chunksize=20),(None for _ in iter(int,1))): F+=1; nl+=n; H+=h; E+=e
    print('files',F,'lines',nl,'place hits',len(H),'element hits',len(E))
    J=json.load(gzip.open(S+'known/supp.json.gz')); print('collected orbits',len(J))
    for k,e in EL.items():
        for o in J:
            try:
                if abs(o['a']/e['a']-1)<.12 and abs(o['e']-e['e'])<.12 and abs(o['i']-e['i'])<1.5 and abs((o['node']-e['node']+180)%360-180)<5: E.append((k,'supp',json.dumps(o)))
            except (KeyError,TypeError): pass
    json.dump(dict(files=F,lines=nl,places=H,elements=E),open(S+'known/lists.json','w'))
    from collections import Counter; print(Counter((h[1],'dated' if h[0] else 'no date') for h in H)); 
    for h in sorted(H,key=lambda h:(h[1],h[0] is None,h[2])): 
        print(h[1],'at its own date: %s'%(h[0],),'| nearest path point',h[2],'JD %.0f'%h[3],round(h[4],4),round(h[5],4),h[6][-70:],'|',h[7][:120])
    print('ELEMENTS'); [print(*e) for e in E if e[0]!='A6']
