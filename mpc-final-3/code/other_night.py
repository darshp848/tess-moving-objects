"""Is the source of 414278 (25 Feb 2015) a fixed one? Aperture light at its place on 15 Dec 2018 (803305, r) against blank places. python other_night.py IMAGE414278 IMAGE803305 RA DEC"""
import sys,numpy as np,sep,warnings;warnings.filterwarnings('ignore')
from astropy.io import fits;from astropy.wcs import WCS
ra,de=map(float,sys.argv[3:]);Q=[]
for f in sys.argv[1:3]:
    h=fits.open(f);x=[y for y in h if y.data is not None][0];a=x.data.astype(np.float32);bg=sep.Background(a,bw=64,bh=64);s=a-bg.back();w=WCS(x.header);px,py=map(float,w.all_world2pix(ra,de,0));r=3.
    o=sep.extract(s,4,err=bg.globalrms);rng=np.random.default_rng(1);ny,nx=s.shape;b=rng.uniform([30,30],[nx-30,ny-30],(4000,2));from scipy.spatial import cKDTree;b=b[cKDTree(np.c_[o['x'],o['y']]).query(b)[0]>12];fl=sep.sum_circle(s,b[:,0],b[:,1],r)[0];sd=1.4826*np.median(abs(fl-np.median(fl)));m=[float(sep.sum_circle(s,[px+i],[py+j],r)[0][0]) for i in(-2,0,2) for j in(-2,0,2)]
    Q.append((s,w,o));print(f.split('/')[-1],'pix',round(px),round(py),'S/N at place',round(m[4]/sd,1),'largest within 0.75 arcsec',round(max(m)/sd,1),'flux/sd',round(m[4],1),round(sd,1));Q[-1]+=(m[4],sd)
A,B=Q;ra1,d1=A[1].all_pix2world(A[2]['x'],A[2]['y'],0);x,y=B[1].all_world2pix(ra1,d1,0);ok=(x>20)&(x<B[0].shape[1]-20)&(y>20)&(y<B[0].shape[0]-20);fa=sep.sum_circle(A[0],A[2]['x'][ok],A[2]['y'][ok],3.)[0];fb=sep.sum_circle(B[0],x[ok],y[ok],3.)[0];g=(fa>30*A[4])&(fa<3000*A[4]);k=np.median(fb[g]/fa[g]);print('stars in common',g.sum(),'flux ratio',round(float(k),2),'expected S/N of a fixed source in the second image',round(float(A[3]*k/B[4]),1))
