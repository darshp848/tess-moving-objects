"""Find and store the CCDs of an exposure that hold part of the predicted region, and list older images there. feb.py REF_ooi_f_v1 MJDMID POST"""
import sys; from joint import *; from getdl import cut,ThreadPoolExecutor,D as DD; from getccd import ccds; from astropy.io import fits; from astropy.wcs import WCS
ref,t,post=sys.argv[1],float(sys.argv[2]),sys.argv[3]; P=np.load(D+post); O,_=orbits(P,[t]); U=O.seen(*observer(t,'W84'))[0]; md=np.median(U,1); RA,DE=[float(v) for v in known.unit2sky(md/np.linalg.norm(md))]; e,n=f.offsets(U,RA,DE); C=np.cov(e,n); d=np.c_[e-e.mean(),n-n.mean()]; g=((d@np.linalg.inv(C))*d).sum(1)<9.21; ra=RA+e[g]/3600/np.cos(np.radians(DE)); de=DE+n[g]/3600
def one(x):
    try: q=cut(ref,x,RA,DE,tries=2)
    except Exception as ex: return x,None,str(ex)[:50]
    W=WCS(q.header); X,Y=W.all_world2pix(RA,DE,0)
    if max(abs(X-1023)-1023,0)+max(abs(Y-2047)-2047,0)>6000: return x,0,''
    X,Y=W.all_world2pix(ra,de,0,quiet=True); s=float(((X>5)&(X<2040)&(Y>5)&(Y<4088)).mean())
    if s>.005: fits.PrimaryHDU(q.data,q.header).writeto(DD/f'{ref[:17]}_ooi_{x:02d}.fits',overwrite=True); z=cut(ref.replace('_ooi_','_ood_'),x,RA,DE); fits.PrimaryHDU(z.data,z.header).writeto(DD/f'{ref[:17]}_ood_{x:02d}.fits',overwrite=True)
    return x,s,q.header.get('EXTNAME')
with ThreadPoolExecutor(4) as p: R=list(p.map(one,range(1,62)))
print('place',RA,DE,'CCDs with a share of the region',[r for r in R if r[1]],'failed',[r for r in R if r[1] is None],flush=True)
