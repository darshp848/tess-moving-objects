"""Aperture flux with a local sky ring at one place in every Legacy viewer image. Noise from 400 random places in the same cutout.  forced.py RA DEC"""
import sys; a_=sys.argv; sys.argv=['x']; sys.path[:0]=['/home/user/tess-moving-objects/results/followup/code_d/s7']
from check import *; from scipy.ndimage import median_filter
ra,de=float(a_[1]),float(a_[2])
for n_,rf in sorted(f.legacy_at(ra,de),key=lambda z:z[1]):
    m=smap(n_,ra,de,170)
    if m is None: print(rf,'off'); continue
    _,R,Q,s,bad=m; c=np.cos(np.radians(de)); X,Y=(R-ra)*c*3600,(Q-de)*3600
    if np.hypot(X,Y).min()>.3: print(rf,'off'); continue
    def ap(x,y):
        r=np.hypot(X-x,Y-y); g=r<1.1; b=(r>2.5)&(r<5.5)&~bad
        if bad[g].any() or b.sum()<100: return np.nan
        z=s[b]; md=np.median(z); z=z[abs(z-md)<2.5*1.48*np.median(abs(z-md))]; return s[g].sum()-g.sum()*np.median(z)
    rng=np.random.default_rng(0); q=np.array([ap(*rng.uniform(-38,38,2)) for _ in range(400)]); q=q[np.isfinite(q)]; md=np.median(q); sd=1.48*np.median(abs(q-md)); g=(X**2+Y**2<4)&~bad; G=gaussian_filter(np.where(bad,0,s),1.7); print(rf,n_,'S/N %.1f'%((ap(0,0)-md)/sd),'share of random places above it %.3f'%(q>ap(0,0)).mean())
