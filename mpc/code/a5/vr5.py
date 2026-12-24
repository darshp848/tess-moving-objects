"""The two VR nights. 2015: calibrated chips of the Data Lab cutout service (ooi, ood, oow). 2016: only the raw chip is served, so it is reduced here:
overscan per row and amplifier, sky flat = median of the other raw VR frames of the same chip (six of 2015-03-08), own mask and noise map."""
import sys,json,glob,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects/mpc/code/a5'); from m5 import *; from vr5lib import ampsub,reduce
V=S5+'vr/'; out={}
fl=sorted(glob.glob(V+'c4d_150308_*_ori_N2.fits')); st=[]
for p in fl: q=ampsub(fits.open(p)[0]); st.append(q/np.median(q[1000:3000,300:1700]))
flat=np.median(st,0); print(len(fl),'flat frames; frame to frame scatter',np.median(1.48*np.median(abs(np.array(st)-flat),0)))
for n in('c4d_160303_024959','c4d_160303_025255'):
    im,dq,iv,H=reduce(V+n+'_ori_N2.fits',flat)
    b='decam-%d-N2'%H['EXPNUM']; [fits.HDUList([fits.PrimaryHDU(header=H),fits.ImageHDU(d,H)]).writeto(f.D+b+f'_{k}.fits',overwrite=True) for k,d in(('image',im.astype('f4')),('dq',dq.astype('i4')),('iv',iv))]
    out[n]=dict(id=b,ra=110.057626,dec=7.908874,raw=V+n+'_ori_N2.fits',reduced={k:f.D+b+f'_{k}.fits' for k in('image','dq','iv')},note='raw chip N2 (CCDNUM 33) from the Data Lab cutout service; reduced = overscan, sky flat from six VR frames, own mask, unit electrons. Header star solution is the rough one of the telescope: tie it to Gaia yourself, offsets of many arcsec are possible. No calibrated file is served.',flat_frames=fl)
for n in('c4d_150308_025451','c4d_150308_025752'):
    F={k:V+f'{n}_{t}_VR_v1_N10.fits' for k,t in(('image','ooi'),('dq','ood'),('iv','oow'))}; h=fits.open(F['image'])[0].header; b='decam-%d-N10'%h['EXPNUM']
    for k,p in F.items(): q=fits.open(p)[0]; fits.HDUList([fits.PrimaryHDU(header=q.header),fits.ImageHDU(np.maximum(q.data,0) if k=='iv' else q.data,q.header)]).writeto(f.D+b+f'_{k}.fits',overwrite=True)
    out[n]=dict(id=b,ra=109.033537,dec=8.632927,calibrated=F,note='calibrated chip N10 (CCDNUM 41), Community Pipeline V3.6, whole chip from the Data Lab cutout service. No MJD-END in the header.')
json.dump(dict(written='code 1 of A5',how='https://datalab.noirlab.edu/svc/cutout?col=&siaRef=<file>.fits.fz&extn=<n>&POS=..&SIZE=.. ; files and extensions: 2015 ooi/ood/oow_VR_v1 extn 40 (N10); 2016 ori extn 5 (N2)',claimed_places='from the NSC DR2 catalog (mean of two exposures), good to about 0.3 arcsec',images=out),open(S5+'../shared/a5_vr_images.json','w'),indent=1)
