"""Rules Z1, Z2 and the control. z12.py ORBIT.json WORK window(20|22) [JPLNAME]"""
from lib import *
import archives as A
of,W,w=sys.argv[1:4]; name=sys.argv[4] if len(sys.argv)>4 else None; x,cov,ep=load(of); mid=dict([('20',JD20),('22',JD22)])[w]-2400000.5; X=draw(x,cov,3000)
g=np.arange(mid-36,mid+36.1,2.)
if name: P=A.jpl_radec(name,g); from scipy.interpolate import CubicSpline; pr,pd=CubicSpline(g,np.unwrap(P[:,0],period=360)),CubicSpline(g,P[:,1]); print('control',name,'JPL V',P[len(g)//2,4])
else: r_,d_=sky(X[:1],ep,g); from scipy.interpolate import CubicSpline; pr,pd=CubicSpline(g,r_[:,0]),CubicSpline(g,d_[:,0])
place=lambda m:(float(pr(m)),float(pd(m))); tag=(name or 'N1').replace(' ','_')+w; f=f'{W}/list_{tag}.json'
if os.path.exists(f): L,bad=json.load(open(f))
else: L,bad=ztf_list(place,mid-32,mid+32); json.dump([L,bad],open(f,'w'))
Q=choose(L); print(tag,'IRSA images',len(L),'no answer',bad,'chosen',len(Q),flush=True)
t=np.array([r['mjd']+r['exptime']/2/86400 for r in Q]); ra,de=sky(X,ep,t,'ztf')
if name: J=A.jpl_radec(name,t,'I41'); r0,d0=J[:,0],J[:,1]
else: r0,d0=ra[:,0],de[:,0]
E,N=off(ra,de,ra[:,:1],de[:,:1]); half=min(260,int(np.percentile(np.hypot(E,N),99.5))+160); print('cloud 1 sigma arcsec by image, max',E.std(1).max().round(1),N.std(1).max().round(1),'half',half,flush=True)
ok,psi,phi,why=cutouts(Q,r0,d0,half,W+'/cut_'+tag); r,j=window_test(psi,phi,E[ok],N[ok],t[ok]); r['dropped']=why; r['best_orbit_offset_mid_arcsec']=[round(float(E[ok][len(ok)//2,j]),1),round(float(N[ok][len(ok)//2,j]),1)]; r['tag']=tag; F=np.array([Q[i]['filt'] for i in ok]); r['filters']={k:int((F==k).sum()) for k in set(F)}
a,b=read(psi,phi,E[ok][:,j:j+1],N[ok][:,j:j+1]); r['mags']={k:round(float(25+dict(zg=.5,zr=0,zi=-.2)[k]-2.5*np.log10(max(a[F==k].sum()/b[F==k].sum(),1e-9))),2) for k in set(F)}
print(json.dumps(r),flush=True); json.dump(r,open(f'{W}/res_{tag}.json','w'))
if not name: np.savez(f'{W}/win_{tag}.npz',psi=psi,phi=phi,t=t[ok],ra=r0[ok],de=d0[ok],F=F,im=np.array([Q[i]['image'] for i in ok]),best=X[j])
