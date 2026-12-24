import sys; from fit6 import *; from s4rep import rep; import data
G=[x[:5] for x in data.P]; z=np.load(orb.W+'fit2.npz'); A=rep('all',TR,G,z['p']); np.savez(orb.W+'fit3.npz',p=A[0],C=A[1]); B=rep('ground only',[],G,A[0]); np.savez(orb.W+'fit3g.npz',p=B[0],C=B[1])
D2=link.Data(TR); 
for i in (0,1): print('  TESS residual (sigma) of sector',(3,30)[i],D2.white(D2.pred(B[0])-D2.Y,i).round(2))
s=orb.sky(A[0][None],[orb.obs(g[0],g[4]) for g in G])[:,:,0]
for g,q in zip(data.P,s): print('  ',g[8],g[5],'meas-model E %.2f N %.2f'%((g[1]-q[0])*3600*np.cos(np.radians(g[2])),(g[2]-q[1])*3600))
def elements(p):
    e=orb.link.elements(orb.D,p); D=orb.D; rho=1/p[4]; u=p[0]*D.F[0]+p[1]*D.F[1]+D.F[2]; x=D.o0+rho*u; v=rho*(p[2]*D.F[0]+p[3]*D.F[1])+rho*p[5]*u; k=int(round(orb.T0-orb.TG[0])); import archives as Ar
    return dict(bary=[*x,*v],el=Ar.state_to_elements(x-orb.PG[k,0],v-(orb.PG[k+1,0]-orb.PG[k-1,0])/2,orb.T0-2400000.5))
if 1:
    E=elements(A[0]); d=draw(A[0],A[1],200); L=[elements(q)['el'] for q in d]; print('state at JD TDB',orb.T0); print(E['bary']); print({k:(round(E['el'][k],5),round(float(np.std([l[k] for l in L])),5)) for k in E['el']})
for y in ('2013-10-04','2014-10-14','2015-12-27','2016-10-28','2019-10-09','2020-10-01','2021-10-01','2022-08-25','2023-10-01','2024-10-01'):
    o=pr(A[0],A[1],[orb.Time(y).mjd])[0]; print(y,'%.5f %.5f sd %.2f %.2f'%(*o[:2],o[2][0,0]**.5,o[2][1,1]**.5))
print('leave one night out')
nights=[(57383,),(58014,),(58056,),(58410,),(58452,)]
for n in nights:
    g=[x[:5] for x in data.P if int(x[0]) not in n]; h=[x for x in data.P if int(x[0]) in n]; m=M([],g); q=fit(m,A[0])
    for x,o in zip(h,pr(q[0],q[1],[y[0] for y in h])): d,c=off(o,*x[1:4]); print('  ',x[8],'ground only; meas-pred E %.2f N %.2f'%tuple(d),'sd %.2f %.2f chi2 %.2f'%(o[2][0,0]**.5,o[2][1,1]**.5,c),flush=True)
for a,b in ((2,3),(5,6)):
    x,y=sorted(data.P)[a],sorted(data.P)[b]; s=orb.sky(A[0][None],[orb.obs(g[0],'decam') for g in (x,y)])[:,:,0]; c=np.cos(np.radians(x[2])); print('motion',x[8],y[8],'measured E %.2f N %.2f, orbit E %.2f N %.2f, minutes %.2f'%((y[1]-x[1])*c*3600,(y[2]-x[2])*3600,(s[1,0]-s[0,0])*c*3600,(s[1,1]-s[0,1])*3600,(y[0]-x[0])*1440))
import json; e=elements(A[0]); json.dump(dict(epoch_jd_tdb=float(orb.T0),state_bary_icrf_au_aud=[float(v) for v in e['bary']],elements_helio_ecl_J2000={k:float(v) for k,v in e['el'].items()},positions=[dict(zip(('mjd_utc_mid','ra','dec','sigma_arcsec','site','band','mag_ab','sn','image'),x)) for x in sorted(data.P)]),open(orb.W+'orbit.json','w'),indent=1)
