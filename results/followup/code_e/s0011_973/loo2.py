from ref7 import *; import r7
obs=[o for o in json.load(open(D11+'obs2.json')) if o[4]!='m21b']; h=min(K37['fwd'],key=lambda h:abs(h['x']-375.45)); f0=load('g1')
def fit(o,sig=8.): m=J('X',[trk(h['track'])],obs=[x[:4] for x in o],sig=sig); return m.fit(f0['p'])
f=fit(obs); print('ALL chi2 %.1f for %d numbers, TESS part %.1f'%(f['chi'],36+2*len(obs),(f['r'][:36]**2).sum()),el(f)); print('  ground residuals sigma',f['r'][36:-2].reshape(-1,2).round(1).tolist()); print('  TESS residuals arcsec S11',(f['r'][:18].reshape(-1,2)*8).round(1)[::2].tolist(),'S37',(f['r'][18:36].reshape(-1,2)*8).round(1)[::2].tolist(),flush=True); pickle.dump({k:f[k] for k in ('p','C','fr','el','chi')},open(D11+'g2.pkl','wb'))
S=orbit.pack(f['fr'],f['p'][None],np.zeros(1)); print('  barycentric ICRF state at JD',S['jd'][0],S['bary'][0].tolist()); q,e=f['el']['q'],f['el']['e']
Q=orbit.Orbits(S['bary'],S['jd'],2456000,2461700,h=4.); g_=lambda j:known.eph()[0,3].compute(j)/known.AU+known.eph()[3,399].compute(j)/known.AU; t=np.arange(2456100,2461690,20.); r=[float(Q.seen(x,g_(x))[2][0]) for x in t]; print('  least r %.2f near JD %.0f'%(min(r),t[int(np.argmin(r))]),'r now %.2f'%np.interp(2461398.5,t,r))
for d,nm in ((2461398.5,'2026-12-24'),(2461500.5,'2027-04-05')): (ra,de),=[known.unit2sky(orbit.Orbits(*(lambda s:(s['bary'],s['jd']))(orbit.pack(f['fr'],draws(f,200),np.zeros(1))),2458000,2461700,h=4.).seen(d,g_(d))[0])]; V,w=ell(ra,de); print('  ',nm,'geocentre RA %.4f Dec %.4f 1 sigma %.0f x %.0f arcsec'%(ra[0],de[0],w[1],w[0]),flush=True)
NG={'m18':[o for o in obs if o[4] in ('z18','r18','g18')],**{k:[o for o in obs if o[4]==k] for k in ('f19g','f19i','f20r')}}
for k,v in NG.items():
    f=fit([o for o in obs if o not in v]); (ra,de),=where(f,[v[0][0]],[l.site])[0]; V,w=ell(ra,de); d=np.array([(v[0][1]-ra[0])*np.cos(np.radians(de[0])),v[0][2]-de[0]])*3600; print('without',k,'predicted 1 sigma %.1f x %.1f; measured minus predicted E %.2f N %.2f, chi2 %.1f (2 numbers)'%(w[1],w[0],*d,d@np.linalg.inv(V+v[0][3]**2*np.eye(2))@d),flush=True)
# growth curve of the 2018 stack
D=W=0
for n in ('z18','r18','g18'):
    z=np.load(D11+f'cut_{n}.npz'); D=D+z['D']; W=W+z['w']
D=D/np.sqrt(np.maximum(W,1))*(W>1); off={'z18':0}; R=np.hypot(r7.E,r7.N); rg=np.random.default_rng(1); ok=(W>1)
for rad in (1.,1.5,2,3,4,6,8):
    k=int(rad/r7.STP)+1; ii=int(r7.HY/r7.STP); jj=int(r7.HX/r7.STP); yy,xx=np.mgrid[-k:k+1,-k:k+1]; ap=np.hypot(yy,xx)*r7.STP<=rad
    def F(i,j): s=np.s_[i-k:i+k+1,j-k:j+k+1]; w=ok[s]&ap; return D[s][w].sum()/max(w.mean()/ap.mean(),1e-3),w.sum()/ap.sum()
    b=[F(int(rg.integers(60,D.shape[0]-60)),int(rg.integers(60,D.shape[1]-60))) for _ in range(500)]; b=np.array([x for x,c_ in b if c_>.8]); v,c_=F(ii,jj); print('   aperture %.1f arcsec: flux %.0f +- %.0f (unmasked %.2f)'%(rad,v-np.median(b),1.48*np.median(abs(b-np.median(b))),c_))
