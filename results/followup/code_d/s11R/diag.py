"""Why made-up February sources are lost (S10 CCD). Prints counts only."""
import sys; sys.argv=['x','none']; from feb2 import *
ext='21'; refs=J['ccds'][ext]; m0_=Im(f"{J['ref']}_ooi_{ext}",crop=None); print('FWHM "',m0_.fw*PX,'depth',m0_.depth,'zp',m0_.zp)
rng=np.random.default_rng(1); k=rng.permutation(len(E))[:300]; ra,de=RA+E[k]/3600/cd,DE+N[k]/3600; x,y=m0_.w.all_world2pix(ra,de,0,quiet=True); g=(x>15)&(x<2030)&(y>15)&(y<4078); ra,de,x,y=ra[g],de[g],x[g],y[g]; m0_.build([(a,b,23.0) for a,b in zip(x,y)]); print('on the CCD',g.sum())
sn=m0_.sample(ra,de); print('S/N at the place',np.nanpercentile(sn,[5,25,50,75,95]).round(1),'nan',np.isnan(sn).sum())
for r in refs: z=Im(r,crop=None); o=z.sample(ra,de); print(r,'FWHM',round(z.fw*PX,2),'finite',np.isfinite(o).sum(),'S/N below 5',(o<5).sum(),'percentiles',np.nanpercentile(o,[10,50,90]).round(1))
w=np.array([width(m0_,a,b) for a,b in zip(x,y)]); print('width',np.nanpercentile(w,[10,25,50,75,90],axis=0).round(2).tolist())
p=np.array([m0_.zp-2.5*np.log10(max(s*m0_.sd[int(b),int(a)]/m0_.ap,1e-3)) for s,a,b in zip(sn,x,y)]); print('mag',np.nanpercentile(p,[5,50,95]).round(2))
