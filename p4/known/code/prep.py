"""P4 (A36): orbit file and nights. prep.py ORBIT.json OUT_ORB OUT_POS
Main state: the orbit handed over. Errors: from our own fit to seven DECam places (second program of survey-p, 0.15 arcsec each)."""
import sys,json,numpy as np,core,ours
R=[('2015-10-29T00:53:18Z',339.791104,5.900564,'z',488158),('2017-07-21T05:42:20Z',342.977947,8.331214,'r',660462),('2017-07-21T05:44:38Z',342.977926,8.331238,'g',660463),('2017-07-25T06:49:34Z',342.922172,8.332470,'r',661964),('2017-08-21T04:20:01Z',342.470962,8.273685,'r',669945),('2017-08-22T04:01:55Z',342.452591,8.269405,'r',670328),('2024-08-26T06:28:56Z',347.943390,14.822659,'i',1321786)]
j=np.array([ours.iso(r[0]) for r in R]); S=core.Set(core.utc2tdb(j),core.ground(j,'W84'),core.unit(np.array([r[1] for r in R]),np.array([r[2] for r in R])),np.full(len(R),.15))
fr,p,c,ok,V=ours.solve(S); X=core.tostate(p,fr.F,fr.o0); print('own fit',ok,'chi2',c,core.elements(X,fr.t0))
d=json.load(open(sys.argv[1])); d=d.get('A36',d.get('P4',d)); st=d.get('state_barycentric_icrf_au_auperday') or d['state']; ep=d.get('epoch_jd_tdb') or d['epoch']; Y=np.array(st,float); print('given',core.elements(Y,ep))
def pl(X,t0,jd,s='W84'): v=core.look(X,t0,core.utc2tdb(jd),core.ground(jd,s),core.P,core.MASS); return v/np.linalg.norm(v,axis=1)[:,None]
g=pl(Y,ep,j); print('given minus measured, arcsec',(np.linalg.norm(g-S.u,axis=1)*core.AS).round(2)); yy=np.array([2447892.5,2451544.5,2455197.5,2457023.5,2458849.5,2461400.5]); print('given minus own fit 1990 2000 2010 2015 2020 2026',(np.linalg.norm(pl(Y,ep,yy)-pl(X,fr.t0,yy),axis=1)*core.AS).round(2))
json.dump({'A36':dict(state=Y.tolist(),epoch=ep,p=p.tolist(),F=fr.F.tolist(),o0=fr.o0.tolist(),cov=V.tolist(),fit_epoch=fr.t0,el={a:float(b) for a,b in core.elements(Y,ep).items()})},open(sys.argv[2],'w'))
ra=np.degrees(np.arctan2(g[:,1],g[:,0]))%360; de=np.degrees(np.arcsin(g[:,2]))
json.dump({'A36':dict(positions=[dict(utc_mid=r[0],stn='W84',ra_deg=float(a),dec_deg=float(b),mag=None,band=r[3],exp=r[4]) for r,a,b in zip(R,ra,de)])},open(sys.argv[3],'w'),indent=1)
