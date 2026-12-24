import sys,io,json; sys.path[:0]=['/home/user/fu','/home/user/fu/tools/b']
import archives as A, numpy as np, pickle
from astropy.io import fits
from astropy.wcs import WCS
from concurrent.futures import ThreadPoolExecutor
from search import followup as f
_,S=pickle.load(open(sys.argv[1],'rb')); C=f.Cloud(S,1500,-420,420); out={}
for n in sys.argv[2:]:
    def g(k,pos=None):
        h=next(q for q in fits.open(io.BytesIO(A.get('https://datalab.noirlab.edu/svc/cutout',dict(col='',siaRef=n+'_ooi_VR_v1.fits.fz',extn=k,POS=pos or '79.2,9.0',SIZE='0.003,0.003'),timeout=60).content)) if q.data is not None).header; return h
    try: h=g(28)
    except Exception as e: print(n,str(e)[:90]); continue
    t=h['MJD-OBS']+h['EXPTIME']/2/86400; ra,de,L,W=C.middle(t,'decam'); E,N=f.offsets(C.at(t,'decam'),ra,de); u,v=map(float,WCS(h).all_world2pix(ra,de,0)); print(n,'mid',round(t,6),'exp',h['EXPTIME'],'zp',h['MAGZERO'],'place',round(ra,5),round(de,5),'region',round(L,3),round(W,3),'pixel rel. to CCD28',round(u),round(v),flush=True)
    # focal plane: other CCDs are shifted by whole steps from CCD 28 (table of the 2019 headers); check with their own WCS
    T=json.load(open('ccds.json')); c=[k for k,(a,b) in T.items() if -150<u-a<2196 and -150<v-b<4244]; r=[]
    for k in c:
        w=WCS(g(int(k))); x,y=map(float,w.all_world2pix(ra,de,0)); px=w.all_world2pix(ra+E/3600/np.cos(np.radians(de)),de+N/3600,0); on=float(((px[0]>5)&(px[0]<2041)&(px[1]>5)&(px[1]<4089)).mean()); r.append((int(k),round(x),round(y),round(on,2)))
    print('   ',r,flush=True); out[n]=dict(t=t,ccd=r,ra=ra,de=de)
json.dump(out,open('ext_%s.json'%sys.argv[2][4:10],'w'))
