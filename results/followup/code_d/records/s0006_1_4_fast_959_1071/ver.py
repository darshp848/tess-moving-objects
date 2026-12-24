import sys; sys.argv=['x']; sys.path.insert(0,'/home/user/tess-moving-objects/results/followup/code_d')
import requests,json,io,re
from zs import *
import archives as A
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter
def hz(d,jd,site):
    t=requests.get('https://ssd.jpl.nasa.gov/api/horizons.api',params=dict(format='text',COMMAND=f"'{d}'",OBJ_DATA="'NO'",MAKE_EPHEM="'YES'",EPHEM_TYPE="'OBSERVER'",CENTER=f"'{site}'",TLIST="'"+' '.join(f'{j:.6f}' for j in jd)+"'",QUANTITIES="'1,3,9,36'",ANG_FORMAT="'DEG'",CSV_FORMAT="'YES'",EXTRA_PREC="'YES'"),timeout=60).text
    return [[v.strip() for v in l.split(',')][3:9] for l in t.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')]
h,S=pickle.load(open(D0/'orbit.pkl','rb')); T=(58494.11595,58495.11553)
for d in ('2010 TH','2022 BO71'):
    K=known_cloud(S,d); q=K['true']; O=orbit.Orbits(q['bary'],q['jd'],S['t0']+2456930,S['t0']+2457070,h=2.); C=f.Cloud.__new__(f.Cloud); C.O=O; C.T0=2457000+S['t0']
    for t,r in zip(T,hz(f'DES={d};',[x+2400000.5 for x in T],'W84@399')): a,b=f.offsets(C.at(t,'decam'),float(r[0]),float(r[1])); print(d,'our place minus JPL (")',a.round(3),b.round(3))
j=[]
for ra,de in ((86.4,11.8),(87.2,11.8),(86.4,11.3),(87.2,11.3)):
    x=ra/15; H=int(x); M=int((x-H)*60); s=((x-H)*60-M)*60; D_=int(de); Q=(de-D_)*60
    r=requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api',params={'mpc-code':'W84','obs-time':f'{T[0]+2400000.5:.5f}','fov-ra-center':f'{H:02}-{M:02}-{s:05.2f}','fov-dec-center':f'{D_:02}-{int(Q):02}-00.0','fov-ra-hwidth':.35,'fov-dec-hwidth':.25,'vmag-lim':21.5,'two-pass':'true','suppress-first-pass':'true'},timeout=100).json(); j+=r.get('data_second_pass') or []
print(len(j)); num=[x for x in j if re.match(r'\s*\d+ ',x[0])]; print(num[:12])
for x in num[:7]:
    n=x[0].split()[0]; e=hz(f'{n};',[T[0]+2400000.5],'W84@399')[0]; ra,de=float(e[0]),float(e[1])
    for ccd in range(1,63):
        # CCD from the header geometry: 0.3167 deg steps in RA, 0.1642 in Dec (table read before)
        pass
    print(x[0],ra,de,'V',x[6],'rate',e[2],e[3]); json.dump([ra,de],open('v.tmp','w'))
    from concurrent.futures import ThreadPoolExecutor
    def g(k):
        try:
            hd=next(q for q in fits.open(io.BytesIO(A.get('https://datalab.noirlab.edu/svc/cutout',dict(col='',siaRef='c4d_190111_024313_ooi_VR_v1.fits.fz',extn=k,POS=f'{ra:.6f},{de:.6f}',SIZE='0.01,0.01'),timeout=60).content)) if q.data is not None); w=WCS(hd.header); u,v=map(float,w.all_world2pix(ra,de,0)); return k,hd.data.astype(float),w,u,v
        except Exception: return None
    rows=[int(round((12.5355-de)/.1642-.5))]; per=[3,4,5,6,6,7,7,6,6,5,4,3]; st=np.r_[0,np.cumsum(per)]; rr=rows[0]
    if not 0<=rr<12: print('off'); continue
    for q in ThreadPoolExecutor(4).map(g,range(st[rr]+1,st[rr+1]+1)):
        if q is None or not(12<q[3]<q[1].shape[1]-12 and 12<q[4]<q[1].shape[0]-12): continue
        k,d,w,u,v=q; a=gaussian_filter(d-np.nanmedian(d),2.1); s=a/(1.48*np.nanmedian(abs(a-np.nanmedian(a)))); yy,xx=np.indices(s.shape); m=np.hypot(xx-u,yy-v)<11; m=np.where(m,s,-9); y0,x0=np.unravel_index(m.argmax(),m.shape); r_,d_=w.all_pix2world(x0,y0,0); print('  CCD',k,'S/N within 3"',round(float(m.max()),1),'offset E,N',round(float((r_-ra)*3527),2),round(float((d_-de)*3600),2))
