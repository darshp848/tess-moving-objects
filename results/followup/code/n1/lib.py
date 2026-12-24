"""Shared parts for N1: orbit draws, places from a ground site, ZTF list (IRSA), matched-filter cutouts, sums along paths."""
import csv, io, json, os, pickle, sys, time, numpy as np, requests, warnings
warnings.filterwarnings('ignore'); sys.path.insert(0,'/home/user/tess-moving-objects'); sys.path.insert(0,'/home/user/tess-moving-objects/tools/b')
from concurrent.futures import ThreadPoolExecutor
from search import known, orbit; from search.followup import SITE, offsets
from astropy.time import Time; from astropy.coordinates import EarthLocation; import astropy.units as u
R='/home/user/tess-moving-objects/results/followup/'; JD20,JD22=2458855.67,2459593.38
def load(f): j=json.load(open(f)); return np.array(j['bary_icrf_state_au_auday']),np.array(j['cov']),j['epoch_jd_tdb']
def draw(x,cov,n,seed=1): return np.vstack([x,np.random.default_rng(seed).multivariate_normal(x,cov,n-1)])
def observer(mjd,site=None):
    t=Time(mjd,format='mjd',scale='utc'); jd=t.tdb.jd; ob=((known.eph()[0,3].compute(jd)+known.eph()[3,399].compute(jd))/known.AU).T
    if site: s=SITE[site]; ob=ob+EarthLocation.from_geodetic(s[0]*u.deg,s[1]*u.deg,s[2]*u.m).get_gcrs_posvel(t)[0].xyz.to_value(u.au).T
    return jd,ob
def sky(X,ep,mjd,site=None,h=4.):
    """RA, Dec (times, orbits) of barycentric states X at epoch ep."""
    mjd=np.atleast_1d(np.asarray(mjd,float)); jd,ob=observer(mjd,site); O=orbit.Orbits(X,np.full(len(X),ep),min(jd.min(),ep)-20,max(jd.max(),ep)+20,h=h); A=np.array([known.unit2sky(O.seen(j,o)[0]) for j,o in zip(jd,ob)]); return A[:,0],A[:,1]
def off(ra,de,r0,d0): return ((ra-r0+180)%360-180)*np.cos(np.radians(d0))*3600,(de-d0)*3600
UA={'User-Agent':'python-requests'}
def ztf_list(place,lo,hi,step=4.):
    """place(mjd) -> ra, dec. IRSA science-image list around the moving place."""
    g=np.arange(lo+step/2,hi+step/2,step); out={}; bad=[]
    def one(m):
        ra,de=place(m)
        for k in range(8):
            try:
                r=requests.get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci',params=dict(POS=f'{ra:.5f},{de:.5f}',ct='csv'),timeout=(10,60),headers=UA)
                if r.ok and 'obsjd' in r.text: return m,[x for x in csv.DictReader(io.StringIO(r.text)) if abs(float(x['obsjd'])-2400000.5-m)<=step/2 and int(x['infobits'])<33554432]
            except requests.RequestException: pass
            time.sleep(1.5+k)
        return m,None
    with ThreadPoolExecutor(4) as p:
        for m,L in p.map(one,g):
            if L is None: bad.append(float(m)); continue
            for x in L: im=f"ztf_{x['filefracday']}_{int(x['field']):06d}_{x['filtercode']}_c{int(x['ccdid']):02d}_o_q{x['qid']}_sciimg.fits"; out[im]=dict(image=im,mjd=float(x['obsjd'])-2400000.5,filt=x['filtercode'],exptime=float(x['exptime']),maglim=float(x['maglimit']))
    return sorted(out.values(),key=lambda r:r['mjd']),bad
def choose(rows,minlim=20.,night=4,nmax=90):
    k={}; q=[]
    for r in sorted(rows,key=lambda r:-r['maglim']):
        n=(int(r['mjd']),r['filt'])
        if r['maglim']>=minlim and k.get(n,0)<night: k[n]=k.get(n,0)+1; q.append(r)
    return sorted(q[:nmax],key=lambda r:r['mjd'])
def cutouts(rows,ra0,de0,half,cache):
    """psi, phi (1 arcsec pixels) centred on ra0[i], de0[i]; each file cached."""
    import ztf_stack as Z
    os.makedirs(cache,exist_ok=True)
    def one(i):
        r=rows[i]; f=f"{cache}/{r['image'][:-12]}.npz"
        if os.path.exists(f):
            z=np.load(f)
            if z['c'].tolist()==[round(ra0[i],5),round(de0[i],5),half]: return z['a'] if z['a'].ndim==3 else 'cached drop'
        try: a,b=Z.load(r,ra0[i],de0[i],half)
        except Exception as e:
            m=str(e)[:60]
            if 'depth' in m or 'blank' in m: np.savez(f,a=np.zeros(1),c=[round(ra0[i],5),round(de0[i],5),half])
            return m
        s=a/np.sqrt(np.maximum(b,1e-12)); g=b>.3*np.median(b[b>0]) if (b>0).any() else b>0; n=1.48*np.median(np.abs(s[g])) if g.any() else 0; q=None
        if g.mean()>=.3 and .6<n<1.6: m=np.abs(s)>8*n; q=np.array([np.where(m,0,a/n**2),np.where(m,0,b/n**2)],'f4')
        np.savez(f,a=np.zeros(1) if q is None else q,c=[round(ra0[i],5),round(de0[i],5),half]); return 'noise scale or blank' if q is None else q
    with ThreadPoolExecutor(4) as p: z=list(p.map(one,range(len(rows))))
    ok=[i for i,q in enumerate(z) if not isinstance(q,str)]; why={}
    for q in z:
        if isinstance(q,str): why[q]=why.get(q,0)+1
    psi,phi=np.array([z[i][0] for i in ok]),np.array([z[i][1] for i in ok]); w=np.array([np.median(b[b>0]) for b in phi]); f=np.minimum(1,.15*w.sum()/w).astype('f4') if len(w)>7 else np.ones(len(w),'f4'); return ok,psi*f[:,None,None],phi*f[:,None,None],why
def read(psi,phi,E,N,o=(0,0)):
    """Bilinear values (images, orbits)."""
    H=psi.shape[1]//2; x,y=E+o[0]+H,N+o[1]+H; ok=(x>0)&(x<2*H-1)&(y>0)&(y<2*H-1); x,y=np.clip(x,0,2*H-1.01),np.clip(y,0,2*H-1.01); a,b=x.astype(int),y.astype(int); f,g=x-a,y-b; i=np.arange(len(E))[:,None]
    return [((1-g)*((1-f)*M[i,b,a]+f*M[i,b,a+1])+g*((1-f)*M[i,b+1,a]+f*M[i,b+1,a+1]))*ok for M in (psi,phi)]
def sn(a,b): return a.sum(0)/np.sqrt(np.maximum(b.sum(0),1e-9))
def window_test(psi,phi,E,N,mjd,step=30,m=5):
    a,b=read(psi,phi,E,N); s=sn(a,b); j=int(s.argmax()); c=[]
    for x in range(-m,m+1):
        for y in range(-m,m+1):
            if x or y: c.append(float(sn(*read(psi,phi,E,N,(x*step,y*step))).max()))
    c=np.array(c); a,b=a[:,j],b[:,j]; h=len(a)//2; q=lambda k:round(float(a[k].sum()/np.sqrt(max(b[k].sum(),1e-9))),2); s1=a/np.sqrt(np.maximum(b,1e-9)); nights={}
    for t in sorted(set(np.floor(mjd))): k=np.floor(mjd)==t; nights[int(t)]=[int(k.sum()),q(k)]
    return dict(images=len(a),sn=round(float(s[j]),2),nominal_orbit_sn=round(float(s[0]),2),controls=len(c),control_max=round(float(c.max()),2),control_median=round(float(np.median(c)),2),p=round(float((1+(c>=s[j]).sum())/(1+len(c))),4),halves=[q(slice(0,h)),q(slice(h,None))],flux_mag_r=round(float(25-2.5*np.log10(max(a.sum()/b.sum(),1e-9))),2),largest_weight=round(float(b.max()/b.sum()),3),positive_share=round(float((a>0).mean()),2),best_single=round(float(s1.max()),1),nights=nights),j
