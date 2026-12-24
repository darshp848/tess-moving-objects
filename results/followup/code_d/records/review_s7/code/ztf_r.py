"""Reviewer's ZTF stack. ztf_r.py tag mjd_lo mjd_hi : lists images from IRSA along my orbit, gets difference cutouts, stores S/N maps on a sky grid."""
import sys,io,csv,time,pickle,requests,numpy as np,warnings; warnings.filterwarnings('ignore')
sys.path.insert(0,'/home/user/data/fu/review_s7/code'); import rorb as R
from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import gaussian_filter, map_coordinates
from concurrent.futures import ThreadPoolExecutor
W='/home/user/data/fu/review_s7/'; UA={'User-Agent':'python-requests'}; JD0=2458503.668566018
tag,lo,hi=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); F=np.load(W+'fit_all.npy'); s=F[:6]; E=np.load(W+'eph_geo.npy')
def get(u,params=None,tries=4):
    for i in range(tries):
        try:
            r=requests.get(u,params=params,headers=UA,timeout=(10,90))
            if r.status_code==200: return r
            if r.status_code in (400,404): return None
            err=r.status_code
        except requests.RequestException as e: err=type(e).__name__
        time.sleep(2*(i+1))
    print('gave up',u[-80:],err,flush=True); return None
def lst(m):
    k=np.argmin(abs(E[:,0]-m)); ra,de=E[k,1],E[k,2]
    r=get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci',dict(POS=f'{ra:.5f},{de:.5f}',WHERE=f'obsjd>{m-3+2400000.5} AND obsjd<{m+3+2400000.5}',ct='csv'))
    return [] if r is None else list(csv.DictReader(io.StringIO(r.text)))
import os
lf=W+f'ztf/list_{tag}.pkl'
if not os.path.exists(lf):
    with ThreadPoolExecutor(3) as p: L=[q for l in p.map(lst,np.arange(lo+3,hi+3,6.)) for q in l]
    L={q['filefracday']+q['ccdid']+q['qid']:q for q in L}; L=sorted(L.values(),key=lambda q:float(q['obsjd'])); pickle.dump(L,open(lf,'wb'))
L=pickle.load(open(lf,'rb')); print(tag,'listed',len(L),flush=True)
L=[q for q in L if float(q['maglimit'])>=20.3 and int(q['infobits'])==0]; print('maglimit>=20.3 and infobits 0:',len(L),flush=True)
mj=np.array([float(q['obsjd'])-2400000.5+float(q['exptime'])/2/86400 for q in L]); sol=R.integ(s,JD0,np.r_[lo-5,hi+5]+2400000.5); ra,de,_=R.predict(s,JD0,mj,'ztf',sol)
g=np.arange(-50,50.01,.5); GE,GN=np.meshgrid(g,g)
def one(k):
    q=L[k]; ffd=q['filefracday']; u=f"https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci/{ffd[:4]}/{ffd[4:8]}/{ffd[8:]}/ztf_{ffd}_{int(q['field']):06d}_{q['filtercode']}_c{int(q['ccdid']):02d}_o_q{q['qid']}_scimrefdiffimg.fits.fz"
    r=get(u,dict(center=f'{ra[k]:.6f},{de[k]:.6f}',size='130arcsec',gzip='false'))
    if r is None: return None
    try:
        f=fits.open(io.BytesIO(r.content)); h=next(x for x in f if x.data is not None); d=h.data.astype(float); w=WCS(h.header)
    except Exception as e: return None
    bad=~np.isfinite(d); 
    if bad.mean()>.2 or min(d.shape)<100: return None
    d=np.where(bad,0,d-np.nanmedian(d)); sg=max(float(q['seeing']),1.5)/2.355   # seeing is listed in pixels (about 1 arcsec each)
    G=gaussian_filter(d,sg); sd=1.4826*np.median(abs(G-np.median(G)))
    if sd<=0: return None
    X,Y=w.all_world2pix(ra[k]+GE/3600/np.cos(np.radians(de[k])),de[k]+GN/3600,0); m=map_coordinates(G/sd,[Y,X],order=1,cval=np.nan)
    # weight: PSF flux (DN) of mag 22.5 over the noise of the matched filter. The peak of G for a star of flux f is f/(4 pi sg^2)
    zp=float(h.header.get('MAGZP',np.nan)); f225=10**(-0.4*(22.5-zp)); wgt=f225/(4*np.pi*sg**2)/sd
    return dict(k=k,mjd=mj[k],ra=ra[k],de=de[k],filt=q['filtercode'],lim=float(q['maglimit']),see=float(q['seeing']),expt=float(q['exptime']),zp=zp,w=wgt,m=m.astype('f4'),pid=q.get('pid'),field=q['field'],ipac_pub_date=q.get('ipac_pub_date'))
out=[]; t0=time.time()
with ThreadPoolExecutor(4) as p:
    for i,r in enumerate(p.map(one,range(len(L)))):
        if r is not None: out.append(r)
        if i%40==0: print(time.strftime('%H:%M:%S'),tag,i,'of',len(L),'kept',len(out),flush=True); pickle.dump(out,open(W+f'ztf/cut_{tag}.pkl','wb'))
pickle.dump(out,open(W+f'ztf/cut_{tag}.pkl','wb')); print('done',tag,len(out),flush=True)
