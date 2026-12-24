"""CFHT cutouts at the place predicted by a fit; written in the same form as the Data Lab files, astrometry tied to Legacy DR10."""
import sys; a_=sys.argv; sys.argv=['x']; sys.path[:0]=['/home/user/tess-moving-objects/results/followup/code_d/s7']
from check import *; import archives as A,io; from astropy.io import fits; from astropy.wcs import WCS; from scipy.spatial import cKDTree
f.SITE['cfht']=(-155.4689,19.8253,4204); O=D+'dec/'
def main(fitf,out,ims):
    o,s=pickle.load(open(D+fitf,'rb')); s=s[:2000]; t0=ims[0][1]; C=cloud(s,t0-m0-5,t0-m0+5); P=[]
    for n,mjd,ex in ims:
        t=mjd; U=C.at(t,'cfht'); m=U.mean(1); ra,de=[float(v) for v in known.unit2sky(m/np.linalg.norm(m))]; E,N=f.offsets(U,ra,de); cv=np.cov(E,N); p1=C.at(t+1/24,'cfht').mean(1); mv=f.offsets((p1/np.linalg.norm(p1))[:,None],ra,de)
        P.append(dict(ref='cfht_'+n,filt='VR',exp=ex,mjd=t,day=t-m0,ra=ra,de=de,cov=cv.tolist(),names=[],motion=[float(mv[0][0]),float(mv[1][0])])); print(n,'day %.2f'%(t-m0),'%.6f %.6f'%(ra,de),'1 sigma',np.sqrt(np.linalg.eigvalsh(cv)[::-1]).round(2),'motion',np.round(P[-1]['motion'],2))
        fn=O+f'raw_{n}.fits'
        import os
        if not os.path.exists(fn): b=A.get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync',dict(ID=f'cadc:CFHT/{n}p.fits.fz',CIRCLE=f'{ra:.5f} {de:.5f} 0.045'),timeout=150).content; open(fn,'wb').write(b)
        H=fits.open(fn); 
        for i,h in enumerate(H):
            if h.data is None or h.data.ndim!=2: continue
            X,Y=map(float,WCS(h.header).all_world2pix(ra,de,0)); print('   ext',i,h.header.get('EXTNAME'),h.data.shape,round(X),round(Y),{k:h.header.get(k,H[0].header.get(k)) for k in ('MJD-OBS','EXPTIME','GAIN','PHOT_C','SATURATE','IQ_MES')})
    json.dump(P,open(D+out,'w'))
main(a_[1],a_[2],[('2710971',59639.4393171296,40.),('2710972',59639.4412962963,40.),('2710973',59639.4426851852,40.)])
