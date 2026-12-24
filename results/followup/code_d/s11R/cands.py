"""The February sources that fit one orbit: elements, VST coverage of the predicted place, size of the region in other years."""
from pair import *
if __name__=='__main__':
    F=np.load(D+'vst_diff.npz')['F']; n=np.isfinite(F).sum(0); F=None; out=[]
    for i,s in enumerate(SRC):
        b,e,q=orbit3(s); pr=c2d.sf(b['chi2'],b['dof'])
        if pr<.01: continue
        x=np.clip(np.round(e/G_+2200).astype(int),0,NX-1); y=np.clip(np.round(q/G_+1400).astype(int),0,NY-1); c=float((n[y,x]>=2).mean()); P3=np.random.default_rng(0).multivariate_normal(b['p'],b['cov'],100); O,_=orbits(P3,[m0-420,m0+700]); sz=[]
        for d in (-420,-340,-300,250,365,660):
            U=O.seen(*observer(m0+d,'W84'))[0]; m=np.median(U,1); ra,de=known.unit2sky(m/np.linalg.norm(m)); a,c_=f.offsets(U,float(ra),float(de)); sz.append([round(float(v)) for v in np.sqrt(np.maximum(np.linalg.eigvalsh(np.cov(a,c_)),0))[::-1]])
        r=dict(i=i,chi2=round(b['chi2'],2),mag=s['mag'],sn=s['sn'],a=round(b['el']['a'],2),e=round(b['el']['e'],3),inc=round(b['el']['i'],2),vst2=round(c,2),size=sz); out.append(r); print(r,flush=True)
    json.dump(out,open('cands.json','w'),indent=0)
