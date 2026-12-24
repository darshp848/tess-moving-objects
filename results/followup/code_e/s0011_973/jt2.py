"""Two-track orbit without the e < 1 wall; chance rate; brightness."""
from jt import *; import inspect
s=inspect.getsource(joint.J).replace('100 * np.maximum(b - .98, 0)','100 * np.maximum(b - WALL, 0)').replace('.5 * P[:, 5]','.05 * P[:, 5]'); ns=joint.__dict__; ns['WALL']=1.6; exec(s,ns); J=ns['J']
def draws(f,n=300,seed=1): return np.r_[f['p'][None],np.random.default_rng(seed).multivariate_normal(f['p'],f['C'],n)]
def el(f,n=600):
    X=orbit.elements(*f['g'].state(draws(f,n))); return {a:(round(f['el'][a],3),*[round(float(x),3) for x in np.percentile(X[a],[2.5,16,84,97.5])]) for a in ('q','e','i','node','peri','r')}
if __name__=='__main__':
    h=min(K37['fwd'],key=lambda h:abs(h['x']-375.45)); S0=c.cloud(11,tr(XT),n=6000,sig=8.,seed=1)
    for sg in (8.,4.):
        m=J('X',[trk(h['track'])],sig=sg); f,L=m.best(S0,n=4); X=m.res(draws(f,5)); print('sigma',sg,'chi2 %.2f for %d numbers, 6 parameters, p %.3f'%(f['chi'],2*m.nt,chi2.sf(f['chi'],2*m.nt-6)),'starts',L); print('   value, 2.5, 16, 84, 97.5%:',el(f),flush=True)
        r=f['r'][:36].reshape(-1,2)*sg; print('   rms residual arcsec per axis',r.std(0).round(1)); pickle.dump({k:f[k] for k in ('p','C','fr','el','chi')},open(D11+f'free_{sg:.0f}.pkl','wb'))
        # brightness
        P=c.places
        O1,O2=known.tess(11),known.tess(37); Q=orbit.pack(f['fr'],f['p'][None],np.zeros(1)); o=orbit.Orbits(Q['bary'],Q['jd'],2458590,2459350); v=[]
        for O,t in ((O1,1610.34),(O2,2319.94)):
            _,d,r_=o.seen(t+2457000,O(t)); R=np.linalg.norm(O(t)-known.sun_state(t+2457000)[0][0]); v.append((float(r_[0]),float(d[0]),float(np.atleast_1d(known.vmag(0.,.15,0,r_,d,R))[0])))
        print('   r, distance from TESS: S11 %.2f %.2f, S37 %.2f %.2f'%(*v[0][:2],*v[1][:2]),'predicted flux ratio S37/S11 %.2f; measured 0.599/0.855 = %.2f; vr %.4f au/yr'%(10**(-.4*(v[1][2]-v[0][2])),.5993/.8553,0),flush=True)
    # chance: all S37 1-2 fast peaks z>=6.5 (forward, and reversed ones moved as forward tracks) plus the found track shifted
    m0=0; rng=np.random.default_rng(3); ok=[]; b=json.load(open('/home/user/tess-moving-objects/results/followup/predictions_s0011_973.json'))['families']['A backward']['boxes'][0]
    for lab,L in (('forward',B37['fwd']),('reversed',B37['rev'])):
        n=0; k=0
        for p in L:
            if p['z']<6.5: continue
            sgn=1 if lab=='forward' else -1; vx,vy=sgn*p['vx'],sgn*p['vy']; n+=1; inb=b['x_box'][0]<=p['x']<=b['x_box'][1] and abs(p['y']-np.polyval(b['y_poly_in_x'],p['x']))<=b['tol_px'] and b['v_box']['vx'][0]<=vx<=b['v_box']['vx'][1] and b['v_box']['vy'][0]<=vy<=b['v_box']['vy'][1]; k+=inb
        print('peaks with z>=6.5',lab,n,'in the box',k)
    c.SIG=8.; good=0; N=60
    for _ in range(N):
        dx,dy=rng.uniform(-1.6,3.8),rng.uniform(-1.3,1.3); f_,L=J('X',[trk(h['track'],dx,dy)],sig=8.).best(S0,n=2); g=chi2.sf(f_['chi'],30)>1e-3 and f_['el']['e']<1.02; good+=g
    print('the S37 track moved to %d random places in a 5.4 x 2.6 deg field: %d give a joint orbit with p>0.001 and e<1.02'%(N,good))
