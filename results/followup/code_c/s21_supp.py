"""s21_supp.py CHAIN : reported-object list (supp.json: SkyDex and other tables merged) against the fitted orbit, by orbit plane and by a, e, i."""
import sys,json,numpy as np; import s21_near as N
P=N.orb.np.load(N.orb.W+sys.argv[1]); L=[N.ecl(p) for p in P[::max(1,len(P)//200)]]; m={k:float(np.median([l[k] for l in L])) for k in L[0]}; print('orbit',{k:round(v,3) for k,v in m.items()})
S=json.load(open('/home/user/work/kd/supp.json')); print(len(S),'entries, keys',list(S[0]),'example',S[0])
pole=lambda i,O:np.array([np.sin(i)*np.sin(O),-np.sin(i)*np.cos(O),np.cos(i)]); h=pole(*np.radians([m['i'],m['node']])); R=[]; T=[]
for r in S:
    if None not in (r.get('i'),r.get('node')): R.append((float(np.degrees(np.arccos(np.clip(h@pole(*np.radians([r['i'],r['node']])),-1,1)))),r))
    if None not in (r.get('i'),r.get('a'),r.get('e')) and abs(r['a']/m['a']-1)<.15 and abs(r['e']-m['e'])<.12 and abs(r['i']-m['i'])<4: T.append(r)
R.sort(key=lambda x:x[0]); print('nearest planes')
for d,r in R[:12]: print('%.2f'%d,r)
print('similar a, e, i'); [print(r) for r in T]
