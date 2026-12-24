"""Search the SkyDex clone for the orbit: any line (or 6-line window) with i near 18.47/18.45 and node near 237.4, or a near 41.6-41.75 with i; CSV rows; viewer 'el' blocks; coords near the track."""
import os,re,sys,numpy as np
ROOT='/home/user/macrogrants/skydex'; num=re.compile(r'(?<![\w.])-?\d+\.\d+'); hits=[]; nfiles=0; nel=0; E=np.load('/home/user/data/fu/review_s7/eph_geo.npy')
def near(v,lo,hi): return any(lo<=x<=hi for x in v)
for dp,dn,fn in os.walk(ROOT):
    if '.git' in dp: continue
    for f in fn:
        p=os.path.join(dp,f)
        if not f.lower().endswith(('.md','.csv','.json','.txt','.tsv','.yaml','.yml','.dat','.ecsv','.py','.html')) or os.path.getsize(p)>60e6: continue
        try: L=open(p,errors='replace').read().split('\n')
        except Exception: continue
        if not re.search(r'(?i)trans-neptun|\bTNO|kuiper|minor planet|\bMPC\b|centaur|plutino|classical',' '.join(L)[:400000]): continue
        nfiles+=1; V=[[float(x) for x in num.findall(l)] if len(l)<5000 else [] for l in L]
        for k in range(len(L)):
            w=[x for v in V[k:k+8] for x in v]
            # viewer block: i and node within 8 lines
            if near(V[k],18.38,18.56) and near(w,237.0,237.8): hits.append(('i+node',p,k+1,L[k][:200]))
            # one row: a and i (and maybe e)
            if near(V[k],41.4,41.9) and near(V[k],18.38,18.56): hits.append(('a+i same line',p,k+1,L[k][:260]))
            if near(V[k],36.1,36.5) and near(V[k],18.30,18.62) and near(V[k],0.115,0.14): hits.append(('q+e+i same line',p,k+1,L[k][:260]))
        t='\n'.join(L)
        for m in re.finditer(r'el:\s*\n((?:\s+\w+:\s*[-\d.eE]+\s*\n)+)',t):
            nel+=1; d=dict(re.findall(r'(\w+):\s*([-\d.eE]+)',m.group(1)))
            try:
                a,e,i,O=float(d.get('a',0)),float(d.get('e',0)),float(d.get('i',0)),float(d.get('node',d.get('om',0)))
                if abs(i-18.47)<1.0 and abs((O-237.4+180)%360-180)<4: hits.append(('el block',p,0,str(d)))
            except Exception: pass
print('files read',nfiles,'viewer element blocks',nel)
for h in hits: print(h[0],'|',h[1].replace(ROOT+'/',''),'line',h[2],'|',h[3])
print('hits',len(hits))
