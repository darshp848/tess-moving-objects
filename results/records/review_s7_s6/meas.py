"""Reviewer's DECam measurement. python meas.py NAME  -> NAME_meas.json, cutouts in cut/"""
import numpy as np, sys, os, json, gzip, time, requests, warnings
sys.path.insert(0,'/home/user/review7'); import orb
from astropy.io import fits; from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter, maximum_filter
from concurrent.futures import ThreadPoolExecutor
warnings.filterwarnings('ignore')
name=sys.argv[1]; C=json.load(open(name+'_cover.json')); S=np.load(name+'_state.npy'); t0,s=S[0],S[1:]
V='https://www.legacysurvey.org/viewer/'; UA={'User-Agent':'research-script/1.0'}; os.makedirs('ccd',exist_ok=True); os.makedirs('cut',exist_ok=True)
def dl(a):
    layer,c=a; f='ccd/%s_%s.fits'%(layer,c)
    if os.path.exists(f): return f
    for k in range(3):
        try:
            r=requests.get(V+'image-data/%s/%s'%(layer,c),headers=UA,timeout=180)
            if r.status_code==200 and len(r.content)>1e5:
                b=r.content; open(f,'wb').write(gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b); return f
        except Exception: pass
        time.sleep(3+4*k)
    return None
_c={}
def load(layer,c):
    if (layer,c) in _c: return _c[(layer,c)]
    f=dl((layer,c))
    if f is None: _c[(layer,c)]=None; return None
    h=fits.open(f); p=h[0].header; q=h[-1].header; a=np.array(h[-1].data,'f4'); w=WCS(q)
    if len(_c)>14: _c.clear()
    fw=float(q.get('FWHM') or 4.5); m=dict(fwhm=fw,exptime=float(p.get('EXPTIME') or 0),mjd=float(p.get('MJD-OBS') or 0)+float(p.get('EXPTIME') or 0)/172800,magzero=float(p.get('MAGZERO') or np.nan),filt=str(p.get('FILTER'))[:2].strip())
    _c[(layer,c)]=(a,w,m); return _c[(layer,c)]
def snmap(layer,c,ra,de,half=260):
    L=load(layer,c)
    if L is None: return None
    a,w,m=L; x,y=map(float,w.all_world2pix(ra,de,0)); xi,yi=int(round(x)),int(round(y))
    if not(8<xi<a.shape[1]-8 and 8<yi<a.shape[0]-8): return None
    y0,x0=max(0,yi-half),max(0,xi-half); sub=a[y0:yi+half+1,x0:xi+half+1].astype(float); bad=~np.isfinite(sub)|(sub==0)
    med=np.median(sub[~bad]) if (~bad).any() else 0; sub=np.where(bad,0,sub-med); sg=m['fwhm']/2.355
    # local background: subtract a wide median-like smooth
    G=gaussian_filter(sub,sg); sd=1.4826*np.median(np.abs(G[~bad]-np.median(G[~bad]))); G=G-np.median(G[~bad])
    yy,xx=np.indices(sub.shape); R,D=w.all_pix2world(xx+x0,yy+y0,0)
    return dict(sn=G/sd,G=G,sd=sd,R=R,D=D,im=sub,bad=bad,m=m,x=x-x0,y=y-y0,sg=sg)
def at(q,ra,de,rad):
    c=np.cos(np.radians(de)); d=np.hypot((q['R']-ra)*c,(q['D']-de))*3600; h=d<=rad
    if not h.any(): return None
    i=np.argmax(np.where(h,q['sn'],-1e9)); j=np.unravel_index(i,d.shape); return float(q['sn'][j]),j,float(d[j])
def width(q,j):
    """Gaussian FWHM from second moments in a 4-sigma box around the peak, relative to header FWHM"""
    r=int(np.ceil(3*q['sg'])); y,x=j; b=q['im'][y-r:y+r+1,x-r:x+r+1]
    if b.shape!=(2*r+1,2*r+1): return np.nan,np.nan,np.nan
    yy,xx=np.indices(b.shape)-r; ap=np.hypot(xx,yy)<=r; f=np.where(ap,b,0); t=f.sum()
    if t<=0: return np.nan,np.nan,np.nan
    cx=(f*xx).sum()/t; cy=(f*yy).sum()/t; v=(f*((xx-cx)**2+(yy-cy)**2)).sum()/t/2
    return (2.355*np.sqrt(v)/q['m']['fwhm'] if v>0 else np.nan),cx,cy
jdobs=lambda mjd: orb.obs_pos([mjd],'W84')
out=[]; rng=np.random.default_rng(7)
# download all needed first, 4 at a time
need=set()
for e in C:
    for layer,v in e['cover'].items():
        need.add((layer,v['ccd'])); [need.add((layer,o[0])) for o in v['others']]
        break
with ThreadPoolExecutor(4) as ex: list(ex.map(dl,sorted(need)))
for e in C:
    layer,v=next(iter(e['cover'].items())); L=load(layer,v['ccd'])
    if L is None: out.append(dict(exp=e['exp'],status='no image')); continue
    m=L[2]; jd,ob=jdobs(m['mjd']); P=orb.Prop(s,t0,jd.min(),jd.max()); ra,de,_=orb.radec(P,jd,ob); ra,de=float(ra[0]),float(de[0])
    q=snmap(layer,v['ccd'],ra,de)
    if q is None: out.append(dict(exp=e['exp'],status='edge')); continue
    oth=[]
    for o in v['others']:
        try: qq=snmap(layer,o[0],ra,de,half=200)
        except Exception: qq=None
        if qq is not None: oth.append((o[1],o[2],qq))
    def test(r0,d0,rad=1.0):
        a=at(q,r0,d0,rad)
        if a is None: return None
        sn,j,dist=a; pr,pd=float(q['R'][j]),float(q['D'][j]); ov=[]
        for nm,fl,qq in oth:
            b=at(qq,pr,pd,0.6)
            if b is not None: ov.append((nm,fl,round(b[0],1)))
        wr,cx,cy=width(q,j)
        return dict(sn=sn,dist=dist,ra=pr,dec=pd,others=ov,omax=max([o[2] for o in ov]) if ov else None,width=wr,j=j,cx=cx,cy=cy)
    T=test(ra,de); c=np.cos(np.radians(de)); npass=0; nt=0; hi=[]
    while nt<50:
        ang=rng.uniform(0,2*np.pi); rr=rng.uniform(15,60); t=test(ra+rr*np.cos(ang)/3600/c,de+rr*np.sin(ang)/3600)
        if t is None: continue
        nt+=1; hi.append(t['sn']); npass+=(t['sn']>=5 and t['omax'] is not None and t['omax']<3.5)
    j=T['j']; 
    # centroid place
    yy,xx=j; 
    from astropy.wcs.utils import pixel_to_skycoord
    # flux: matched-filter amplitude -> total flux for Gaussian psf
    flux=q['G'][j]*4*np.pi*q['sg']**2; mag=m['magzero']+2.5*np.log10(m['exptime'])-2.5*np.log10(flux) if flux>0 else None; mag_b=m['magzero']-2.5*np.log10(flux) if flux>0 else None
    depth5=m['magzero']+2.5*np.log10(m['exptime'])-2.5*np.log10(5*q['sd']*4*np.pi*q['sg']**2)
    r=dict(exp=e['exp'],ccd=v['ccd'],filt=m['filt'],exptime=m['exptime'],mjd_mid=m['mjd'],pred_ra=ra,pred_dec=de,sn_at_centre=float(q['sn'][int(round(q['y'])),int(round(q['x']))]),sn=T['sn'],dist=T['dist'],dE=(T['ra']-ra)*c*3600,dN=(T['dec']-de)*3600,ra=T['ra'],dec=T['dec'],width=T['width'],others=T['others'],omax=T['omax'],shift_pass=int(npass),shift_max=float(np.max(hi)),mag_zp_exptime=mag,mag_zp_only=mag_b,depth5_zp_exptime=float(depth5),fwhm_px=m['fwhm'],frac_bad=float(q['bad'][int(q['y'])-6:int(q['y'])+7,int(q['x'])-6:int(q['x'])+7].mean()))
    r['R1']=bool(T['sn']>=5); r['R2']=None if T['omax'] is None else bool(T['omax']<3.5); r['R3']=bool(npass<=1); r['R4']=bool(np.isfinite(T['width']) and 0.7<=T['width']<=1.5); r['pass']=bool(r['R1'] and r['R2'] and r['R3'] and r['R4'])
    out.append(r); yc,xc=int(round(q['y'])),int(round(q['x'])); np.savez('cut/%s_%s.npz'%(name,e['exp']),im=q['im'][yc-40:yc+41,xc-40:xc+41],sn=q['sn'][yc-40:yc+41,xc-40:xc+41],oth=np.array([qq['sn'][int(round(qq['y']))-40:int(round(qq['y']))+41,int(round(qq['x']))-40:int(round(qq['x']))+41] for nm,fl,qq in oth if qq['sn'][int(round(qq['y']))-40:int(round(qq['y']))+41,int(round(qq['x']))-40:int(round(qq['x']))+41].shape==(81,81)][:6]))
    print(json.dumps({k:(round(x,3) if isinstance(x,float) else x) for k,x in r.items()}),flush=True)
    json.dump(out,open(name+'_meas.json','w'))
