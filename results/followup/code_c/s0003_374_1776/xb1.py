"""Our orbit (2015-2020 data only) against the MPC observations of 2026 XB1, December 2026. Site 587 = Sormano; Z10 taken at the geocentre-like place of 587 (error < 0.3 arcsec)."""
from fit6 import *; import json,data; from s4rep import rep
orb.SITE['587']=(9.2283,45.8828,1000.)
O=json.load(open(orb.W+'out/xb1.json'))[0]['OBS80'].split('\n'); X=[]
for l in O:
    if len(l)<60: continue
    y,m,d=l[15:32].split() if ' ' in l[15:32].strip() else (0,0,0); mj=orb.Time(f'{y}-{m}-{int(float(d)):02d}').mjd+float(d)%1; r=[float(v) for v in l[32:44].split()]; q=l[44:56].split(); s=-1 if q[0][0]=='-' else 1
    X.append((mj,15*(r[0]+r[1]/60+r[2]/3600),s*(abs(float(q[0]))+float(q[1])/60+float(q[2])/3600),.4,'587'))
z=np.load(orb.W+'fit3.npz'); g=np.load(orb.W+'fit3g.npz')
for n,f in (('TESS + ground',z),('ground only 2015-2018',g)):
    P=pr(f['p'],f['C'],[x[0] for x in X],'587'); print(n,'predicted sd %.2f %.2f arcsec, correlation %.2f'%(P[0][2][0,0]**.5,P[0][2][1,1]**.5,P[0][2][0,1]/np.sqrt(P[0][2][0,0]*P[0][2][1,1])))
    for x,o in zip(X,P): d,c=off(o,*x[1:4]); print('   %.4f measured minus predicted E %.2f N %.2f chi2 %.2f'%(x[0],*d,c))
G=[x[:5] for x in data.P]; A=rep('ground 2015-2018 + 2026 XB1 observations',[],G+X,z['p']); B=rep('all, with both TESS tracks',TR,G+X,A[0]); np.savez(orb.W+'fit4.npz',p=B[0],C=B[1])
r=M([],G+X).res(B[0]); n=len(G)+len(X); print('rms of XB1 residuals arcsec E %.2f N %.2f'%(np.std(r[len(G):n])*.4,np.std(r[n+len(G):2*n])*.4))
exec(open(orb.W+'code/s6.py').read().split('def elements(p):')[1].join(['def elements(p):','']).split('if 1:')[0])
e=elements(B[0]); d=draw(B[0],B[1],200); L=[elements(q)['el'] for q in d]; print('state JD TDB',orb.T0,[float(v) for v in e['bary']]); print({k:'%.5f +- %.5f'%(e['el'][k],np.std([l[k] for l in L])) for k in e['el']})
json.dump(dict(object='2026 XB1 = GCT0204',epoch_jd_tdb=float(orb.T0),note='osculating at S3 mid-time; fit to 2 TESS tracks, 7 DECam positions 2015-2018 and 13 MPC positions of Dec 2026',state_bary_icrf_au_aud=[float(v) for v in e['bary']],elements_helio_ecl_J2000={k:float(v) for k,v in e['el'].items()},positions=[dict(zip(('mjd_utc_mid','ra','dec','sigma_arcsec','site','band','mag_ab','sn','image'),x)) for x in data.P]),open(orb.W+'orbit_final.json','w'),indent=1)
