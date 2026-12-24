"""Catalogued orbits near the plane, size and shape of the two-sector orbit: MPC file (states of 2020), supplement of reported orbits, Han et al. 2026 table."""
import gzip,json,csv,io,subprocess,sys; from orb import *
X=np.load(D+'out/cloud2.npz')['X']; e=elements(X); b={k:float(v[0]) for k,v in e.items()}; print(b)
pole=lambda i,O:np.array([np.sin(np.radians(O))*np.sin(np.radians(i)),-np.cos(np.radians(O))*np.sin(np.radians(i)),np.cos(np.radians(i))]); p0=pole(b['i'],b['node'])
o=np.load('/home/user/tess_cache/known/orbits.npz',allow_pickle=True); print({k:o[k].shape for k in o.files})
S=json.load(gzip.open('/tmp/claude-0/s/970468422952/scratchpad/supp.json.gz')); print('reported orbits',len(S),S[0]); R_=[]
for r in S:
    if None in (r.get('i'),r.get('node')): continue
    ang=np.degrees(np.arccos(np.clip(pole(r['i'],r['node'])@p0,-1,1))); 
    if ang<4: R_.append((ang,r['name'],r['a'],r['e'],r['i'],r['node'],r['peri'],r['H']))
for x in sorted(R_,key=lambda x:x[0])[:12]: print(' reported',x)
t=subprocess.run(['git','-C','/home/user/tess-moving-objects','show','origin/known-desk:tools/k/han_elements.csv'],capture_output=True,text=True).stdout; print(t[:300])
with gzip.open('/home/user/tess_cache/known/MPCORB.DAT.gz','rt',encoding='latin1') as f:
    for l in f:
        if l.startswith('-----'): break
    H=[];n=0
    for l in f:
        try: w,O,i,ec,a=[float(l[p:q]) for p,q in ((37,46),(48,57),(59,68),(70,79),(92,103))]
        except ValueError: continue
        if a*(1+ec)<9: continue
        n+=1; ang=np.degrees(np.arccos(np.clip(pole(i,O)@p0,-1,1))); H.append((ang,l[166:194].strip(),l[8:13],a,ec,i,O,w,a*(1-ec),l[105],l[117:126],l[127:136]))
print(n,'MPC orbits with aphelion over 9 au'); H.sort(key=lambda x:x[0])
for x in H[:15]: print(' ',x)
print('q 9 to 15, i 24 to 32:'); [print('  ',x) for x in H if 9<x[8]<15 and 24<x[5]<32]
