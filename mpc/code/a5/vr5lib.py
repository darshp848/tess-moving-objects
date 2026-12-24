"""Reduction of a raw chip: overscan, flat, mask, noise map (used by vr5.py and vr2015.py)."""
from m5 import *
from scipy.ndimage import median_filter
def ampsub(h):
    a=h.data.astype(float); H=h.header; o=np.zeros((4096,2048)); 
    for k,x in(('A',0),('B',1024)):
        s=lambda v:[int(q) for q in v.strip('[]').replace(',',':').split(':')]; b=s(H['BIASSEC'+k]); d=s(H['DATASEC'+k]); ov=np.median(a[b[2]-1:b[3],b[0]-1:b[1]],1); ov=np.convolve(np.pad(ov,15,'edge'),np.ones(31)/31,'valid'); o[:,x:x+1024]=(a[d[2]-1:d[3],d[0]-1:d[1]]-ov[:,None])*H['GAIN'+k]
    return o
def reduce(p,flat):
    h=fits.open(p)[0]; e=ampsub(h); good=(flat>.5)&(flat<1.5); im=np.where(good,e/np.where(good,flat,1),0); raw=h.data[:4096,56:2104]; dq=(~good)|(raw>42000); sky=np.median(im[good]); 
    ed=np.zeros_like(dq); ed[:15]=ed[-15:]=True; ed[:,:15]=ed[:,-15:]=True; dq|=ed
    # single hot or dead pixels and cosmic rays: far above the neighbours' median, sharper than a star can be
    md=median_filter(im,3); sg=np.sqrt(np.maximum(md,1)+49); med5=median_filter(im,5); cr=(im-md>6*sg)&(im-md>1.2*np.maximum(med5-sky,0)+6*sg); dq|=cr
    var=(np.maximum(sky,1)+49)/np.where(good,flat,1)+ (sky*.004)**2*0; iv=np.where(dq,0,1/var).astype('f4')
    H=h.header.copy(); [H.remove(k) for k in('BZERO','BSCALE') if k in H]
    # raw header CRPIX refers to the full raw frame; the cut starts at column 57
    H['CRPIX1']-=56; H['SATURATE']=42000*4.; H['GAINA']=H['GAINB']=1.; H['FWHM']=4.; H.pop('DATASEC',None)
    o=sep.extract(np.ascontiguousarray(im-sep.Background(np.ascontiguousarray(im),mask=dq,bw=128,bh=128).back()),30,err=np.sqrt(sky+49),mask=dq); r,_=sep.flux_radius(np.ascontiguousarray(im-sky),o['x'],o['y'],np.full(len(o),14.),.5,normflux=o['flux']); H['FWHM']=float(2*np.median(r[(o['flag']==0)&(o['flux']>3e4)])); print(p[-34:],'sky e',sky,'FWHM',H['FWHM'],'cr',cr.sum(),h.header['DATE-OBS'])
    return im,dq,iv,H
def frame(p,flat):
    im,dq,iv,H=reduce(p,flat); return Frame(im,dq.astype(int),iv,H,H)
