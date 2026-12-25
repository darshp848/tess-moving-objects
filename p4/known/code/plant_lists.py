"""Control for the lists of positions: 20 rows of each list are moved onto the path of P4 (0.3 arcsec noise); how many come back within 30 arcsec, and the nearest true row."""
import sys,json,numpy as np,core
o=json.load(open(sys.argv[1]))['A36']; X=np.array(o['state']); R={}; rng=np.random.default_rng(3)
for f in sys.argv[3:]:
    z=np.load(f); jd=z['jd']; st=[s.tobytes().decode('latin1') for s in z['stn']]; ok=(jd>2447892)&(jd<2462000); jd=jd[ok]; st=np.array(st)[ok]; u=core.unit(z['ra'][ok],z['dec'][ok]); t=core.utc2tdb(jd); ob=core.earth(t)
    for s in set(st):
        g=core.ground(jd[st==s],s)
        if g is not None: ob[st==s]=g
    d=core.look(X,o['epoch'],t,ob,core.P,core.MASS); d/=np.linalg.norm(d,axis=1)[:,None]; s=np.linalg.norm(d-u,axis=1)*core.AS; k=np.argsort(s)[:3]; nid=np.repeat(z['nid'],z['n'])[ok] if 'nid' in z else None
    nm=lambda i: str(z['names'][nid[i]]) if nid is not None else z['key'][ok][i].tobytes().decode('latin1').strip()
    pk=rng.choice(len(jd),20,replace=False); v=u.copy(); v[pk]=d[pk]+rng.normal(0,.3/core.AS,(20,3)); s2=np.linalg.norm(d-v,axis=1)*core.AS
    R[f]=dict(rows=len(jd),first=float(jd.min()),last=float(jd.max()),within_30arcsec=int((s<30).sum()),within_3arcmin=int((s<180).sum()),nearest=[dict(name=nm(i),sep_arcsec=round(float(s[i]),1),jd=round(float(jd[i]),3)) for i in k],planted=20,planted_found=int((s2[pk]<30).sum()),others_found=int((s2<30).sum()-(s2[pk]<30).sum())); print(f,R[f],flush=True)
json.dump(R,open(sys.argv[2],'w'),indent=1)
