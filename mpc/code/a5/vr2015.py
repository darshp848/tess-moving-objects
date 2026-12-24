"""The place of 8 March 2015 on another night: raw VR frames of 3 March 2016, chip N10, reduced as in vr5.py."""
import glob; from m5 import *; import vr5lib as v
fl=sorted(glob.glob(S5+'vr/c4d_150308_*_ori_N10.fits')); st=[(lambda q:q/np.median(q[1000:3000,300:1700]))(v.ampsub(fits.open(p)[0])) for p in fl]; flat=np.median(st,0); print(len(fl),'flat frames'); R=[]
m=[json.load(open(S5+f'meas_c4d_150308_{t}.json')) for t in('025451','025752')]
for n in('c4d_160303_024402','c4d_160303_024659'):
    F=v.frame(S5+'vr/'+n+'_ori_N10.fits',flat); F.align(m[0]['ra'],m[0]['dec']); P,*_=build(F); zp,zs,nz,_=ps1zp(F,P,109.033537,8.632927,'r')
    for q in m:
        x,y=map(float,F.pix(q['ra'],q['dec'])); b=seek(F,P,x,y,.5); b2=seek(F,P,x,y,2.); E,k,s,_=empty(F,P,x,y,150,450); print(n,q['image'],'xy %.0f %.0f S/N max %.1f, within 2 arcsec %.1f at %.1f %.1f, expected if fixed %.1f; k %.2f nps %d'%(x,y,b[0],b2[0],(b2[1]-x)*PIX,(b2[2]-y)*PIX,10**((zp-q['mag'])/2.5)/s,k,nz),flush=True)
