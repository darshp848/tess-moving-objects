"""Orbit from the positions of the report file (ADES psv) alone, and one place a night. fitfile.py FILE.psv OUT_ORB OUT_POS"""
import sys,json,numpy as np,core,ours
R=[];H=None
for l in open(sys.argv[1]):
    if l.startswith('permID'): H=l.rstrip('\n').split('|')
    elif l[0] not in '#!' and H: R.append(dict(zip(H,l.rstrip('\n').split('|'))))
j=np.array([ours.iso(r['obsTime']) for r in R]); O=np.array([core.ground(a,'568' if r['stn']=='T14' else r['stn'])[0] for a,r in zip(j,R)])
Q=core.Set(core.utc2tdb(j),O,core.unit(np.array([float(r['ra']) for r in R]),np.array([float(r['dec']) for r in R])),np.array([[float(r['rmsRA']),float(r['rmsDec'])] for r in R]))
fr,p,c,ok,V=ours.solve(Q); X=core.tostate(p,fr.F,fr.o0); el=core.elements(X,fr.t0); print('positions',len(R),'converged',ok,'chi2',round(c,2),'of',2*len(R)-6,{k:round(float(v),4) for k,v in el.items()},'epoch',fr.t0)
json.dump({'A36':dict(state=X.tolist(),epoch=fr.t0,p=p.tolist(),F=fr.F.tolist(),o0=fr.o0.tolist(),cov=V.tolist(),el={a:float(b) for a,b in el.items()},chi2=float(c),positions=len(R))},open(sys.argv[2],'w'))
P=[];seen=set()
for a,r,o in zip(j,R,O):
    if r['obsTime'][:10] in seen: continue
    seen.add(r['obsTime'][:10]); v=core.look(X,fr.t0,core.utc2tdb(np.array([a])),o[None],core.P,core.MASS)[0]; v/=np.linalg.norm(v)
    P.append(dict(utc_mid=r['obsTime'][:19]+'Z',stn='568' if r['stn']=='T14' else r['stn'],ra_deg=float(np.degrees(np.arctan2(v[1],v[0]))%360),dec_deg=float(np.degrees(np.arcsin(v[2]))),exp=r['obsSubID'])); print(P[-1])
json.dump({'A36':dict(positions=P)},open(sys.argv[3],'w'),indent=1)
