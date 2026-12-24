"""mkbin.py IMAGE CHIP BAND RA DEC: masked 4x4 binned map as in ext2.py, coordinates E,N in arcsec from the place given; also fixed-place mode."""
import sys,json,gc,os; from orb import *; import dec,det; from scipy.ndimage import binary_dilation; from dlook import zpc,cat
im,chip,band=sys.argv[1:4]; r0,d0=float(sys.argv[4]),float(sys.argv[5]); f0=D+f'out/binF_{im}_{chip}.npz'; B=4
if not os.path.exists(f0):
    k=cat(chip); z=zpc(chip,r0,d0,band); a,w,h=dec.load(chip); a=a.astype('f4'); H,W=[(v//B)*B for v in a.shape]; bad=~np.isfinite(a)|(a==0); m1=binary_dilation(k['sn']>4,iterations=6)
    for p in k['P']:
        mg=(z['zp'] if z else 29.9)-2.5*np.log10(p['flux'])
        if mg<18: R_=(4+3*(18-mg))/.262; x0,x1,y0,y1=[int(v) for v in (max(0,p['x']-R_),p['x']+R_+1,max(0,p['y']-R_),p['y']+R_+1)]; Y_,X_=np.ogrid[y0:min(y1,a.shape[0]),x0:min(x1,a.shape[1])]; m1[y0:y1,x0:x1]|=np.hypot(X_-p['x'],Y_-p['y'])<R_
    m1|=bad; a[m1]=0; g=(~m1)[:H,:W].reshape(H//B,B,W//B,B).sum((1,3)).astype('f4'); f=a[:H,:W].reshape(H//B,B,W//B,B).sum((1,3)).astype('f4'); yy,xx=np.indices(g.shape); ra,de=w.all_pix2world(xx.ravel()*B+1.5,yy.ravel()*B+1.5,0); E,N=det.off(ra,de,r0,d0); np.savez(f0,f=f,g=g,E=E.reshape(g.shape).astype('f4'),N=N.reshape(g.shape).astype('f4'),z=json.dumps(z),fw=k['fw']*.262,r0=r0,d0=d0)
import resource; print('bin',im,chip,'peak memory %d MB'%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024))
