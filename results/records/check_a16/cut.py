"""Outside reviewer, A19 step 1 (copy of review_a24/cut.py, download folder changed). Own DECam cutouts through the public Legacy Surveys viewer, own star tie, own centroid.
Uses only: exposure name, claimed RA/Dec. python cut.py -> cut.json, cut/*.npz"""
import numpy as np, sys, os, json, gzip, time, re, requests, warnings, threading
from astropy.io import fits; from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter
from concurrent.futures import ThreadPoolExecutor
warnings.filterwarnings('ignore')
V='https://www.legacysurvey.org/viewer/'; UA={'User-Agent':'research-script/1.0'}; D='/home/user/check_a16/ccd/'; os.makedirs('cut',exist_ok=True)
P=[l.split() for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'claimed_places.txt')) if l.strip() and l[0]!='#']
RX=re.compile(r'CCD (\S+) (\S+) (\d+) (\w+) , ([\d.]+) sec \(x,y ~ (-?\d+),(-?\d+)\).*?(c4d_\d{6}_\d{6}\w*).*?MJD ([\d.]+)')
def get(url,params=None,t=120):
    for k in range(4):
        try:
            r=requests.get(url,params=params,headers=UA,timeout=t)
            if r.status_code==200: return r
        except Exception as e: pass
        time.sleep(3+5*k)
    return None
def listing(ra,dec,want=None):
    for lay in ('ls-dr10','ls-dr11','ls-dr9'):
        r=get(V+'exposures/',dict(ra='%.5f'%ra,dec='%.5f'%dec,layer=lay),90)
        if r is None: continue
        s=re.sub(r'\s+',' ',re.sub('<[^>]*>',' ',r.text)); L=[dict(filt=m[1],expnum=m[2],ccd=m[3],exptime=float(m[4]),x=int(m[5]),y=int(m[6]),name=m[7][:17],mjd=float(m[8]),lay=lay,id='decam-%s-%s'%(m[2],m[3])) for m in (q.groups() for q in RX.finditer(s))]
        if L and (want is None or any(e['expnum']==want for e in L)): return L
    return L if want else []
def dl(e):
    f=D+'%s_%s.fits'%(e['lay'],e['id'])
    if not os.path.exists(f):
        r=get(V+'image-data/%s/%s'%(e['lay'],e['id']),None,240)
        if r is None or len(r.content)<1e5: return None
        b=r.content; t=f+'.tmp%d'%threading.get_ident(); open(t,'wb').write(gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b); os.replace(t,f)
    return f
def load(e):
    f=dl(e)
    if f is None: return None
    h=fits.open(f); p=h[0].header; q=h[-1].header; a=np.array(h[-1].data,'f4'); hd={k:(q.get(k) if q.get(k) is not None else p.get(k)) for k in ('MJD-OBS','EXPTIME','FWHM','MAGZERO','FILTER','DATE-OBS','EXPNUM','CCDNUM','DETPOS')}
    return a,WCS(q),hd
def cen(im,x,y,sg,rad):
    """peak of smoothed map within rad px of (x,y), then Gaussian-weighted centroid (5 rounds). Returns x,y,peak S/N"""
    xi,yi=int(round(x)),int(round(y)); h=int(rad+4*sg+3)
    if not(h<xi<im.shape[1]-h and h<yi<im.shape[0]-h): return None
    b=im[yi-h:yi+h+1,xi-h:xi+h+1]; G=gaussian_filter(b,sg); yy,xx=np.indices(b.shape); d=np.hypot(xx-h-(x-xi),yy-h-(y-yi)); j=np.unravel_index(np.argmax(np.where(d<=rad,G,-1e30)),b.shape); cx,cy=float(j[1]),float(j[0])
    for _ in range(6):
        w=np.exp(-((xx-cx)**2+(yy-cy)**2)/(2*sg*sg)); t=(w*b).sum()
        if t<=0: break
        nx=cx+2*((w*b*(xx-cx)).sum()/t); ny=cy+2*((w*b*(yy-cy)).sum()/t)
        if abs(nx-cx)>2 or abs(ny-cy)>2: break
        cx,cy=nx,ny
    return cx+xi-h,cy+yi-h,float(G[j])
def prep(a,x,y,half=420):
    xi,yi=int(round(x)),int(round(y)); x0,y0=max(0,xi-half),max(0,yi-half); s=a[y0:yi+half+1,x0:xi+half+1].astype(float); bad=~np.isfinite(s)|(s==0); med=np.median(s[~bad]); s=np.where(bad,0,s-med); return s,x0,y0,bad
def stars(ra,dec,r=0.045):
    """Legacy Surveys DR10 catalogue box (viewer cat.fits). Rows: RA, Dec, pmRA, pmDE, Gaia G (nan if not a Gaia EDR3 star), type, mags g r i z"""
    import io; c=np.cos(np.radians(dec))
    for lay in ('ls-dr10','ls-dr9'):
        q=get(V+lay+'/cat.fits',dict(ralo='%.5f'%(ra-r/c),rahi='%.5f'%(ra+r/c),declo='%.5f'%(dec-r),dechi='%.5f'%(dec+r)),120)
        if q is None or q.content[:6]!=b'SIMPLE': continue
        d=fits.open(io.BytesIO(q.content))[1].data; n=d.names; R=[]
        for o in d:
            ge=str(o['ref_cat']).strip()=='GE'; m={bb:(22.5-2.5*np.log10(o['flux_'+bb]) if ('flux_'+bb) in n and o['flux_'+bb]>0 else np.nan) for bb in 'griz'}
            R.append((float(o['ra']),float(o['dec']),float(o['pmra']) if ge else np.nan,float(o['pmdec']) if ge else np.nan,float(o['gaia_phot_g_mean_mag']) if ge else np.nan,str(o['type']).strip(),m))
        return lay,R
    return None,[]
def measure(e,ra,dec,cat,tag):
    L=load(e)
    if L is None: return dict(status='no image')
    a,w,hd=L; x,y=map(float,w.all_world2pix(ra,dec,0))
    if not(30<x<a.shape[1]-30 and 30<y<a.shape[0]-30): return dict(status='off chip',x=x,y=y)
    s,x0,y0,bad=prep(a,x,y); fw=float(hd['FWHM'] or 4.5); sg=fw/2.355; G=gaussian_filter(s,sg); sd=1.4826*np.median(np.abs(G[~bad]-np.median(G[~bad]))); xl,yl=x-x0,y-y0
    # star tie: PSF sources of the Legacy catalogue, 19<mag<22.5 roughly by S/N in this image
    off=[]
    yr=(float(hd['MJD-OBS'])-57388.5)/365.25
    zz=[]; bnd=str(hd['FILTER'])[:1]
    for (sr,sdc,pr,pdc,g,ty,mg) in cat:
        if ty!='PSF': continue
        isg=np.isfinite(g) and 17.0<g<20.8
        if np.isfinite(pr) and np.isfinite(pdc): sr=sr+pr*yr/3.6e6/np.cos(np.radians(sdc)); sdc=sdc+pdc*yr/3.6e6
        sx,sy=map(float,w.all_world2pix(sr,sdc,0)); sx-=x0; sy-=y0
        if np.hypot(sx-xl,sy-yl)<12 or not(0<sx<s.shape[1] and 0<sy<s.shape[0]): continue
        c=cen(s,sx,sy,sg,4)
        if c is None or c[2]/sd<15: continue
        if np.isfinite(mg.get(bnd,np.nan)) and 17.5<mg[bnd]<21.5: zz.append(mg[bnd]+2.5*np.log10(c[2]))
        if not isg: continue
        r1,d1=w.all_pix2world(c[0]+x0,c[1]+y0,0); off.append(((float(r1)-sr)*np.cos(np.radians(dec))*3600,(float(d1)-sdc)*3600))
    off=np.array(off).reshape(-1,2); o=np.median(off,0) if len(off)>=3 else np.zeros(2); sc=1.4826*np.median(np.abs(off-o),0) if len(off)>=3 else np.full(2,np.nan)
    c=cen(s,xl,yl,sg,1.5/0.263); r=dict(status='ok',image=e['name'],id=e['id'],lay=e['lay'],filt=str(hd['FILTER'])[:1],exptime=hd['EXPTIME'],mjd_mid=float(hd['MJD-OBS'])+float(hd['EXPTIME'])/172800,fwhm_arcsec=fw*0.263,n_tie=len(off),tie_offset=o.round(3).tolist(),tie_scatter=sc.round(3).tolist(),sn_at_place=float(G[int(round(yl)),int(round(xl))]/sd),bad_frac=float(bad[int(yl)-6:int(yl)+7,int(xl)-6:int(xl)+7].mean()))
    if c:
        r1,d1=w.all_pix2world(c[0]+x0,c[1]+y0,0); cd=np.cos(np.radians(dec)); ra1=float(r1)-o[0]/3600/cd; de1=float(d1)-o[1]/3600
        zp=float(np.median(zz)) if len(zz)>=3 else None; r['zp_n']=len(zz); r['zp_scatter']=float(1.4826*np.median(np.abs(np.array(zz)-zp))) if zp else None
        r.update(sn=c[2]/sd,ra=ra1,dec=de1,dE=(ra1-ra)*cd*3600,dN=(de1-dec)*3600,mag=(zp-2.5*np.log10(c[2])) if zp else None,depth5=(zp-2.5*np.log10(5*sd)) if zp else None)
        # width: second moment vs stars not done; ratio of peak at sg to peak at 2 sg (point source 0.4)
        G2=gaussian_filter(s,2*sg); r['peak_ratio_2sg']=float(G2[int(round(c[1])),int(round(c[0]))]/c[2])
        # control: 200 random places 15-90 arcsec away, same 1.5 arcsec search
        rng=np.random.default_rng(3); hi=[]
        for _ in range(200):
            an=rng.uniform(0,2*np.pi); rr=rng.uniform(57,340); cc=cen(s,xl+rr*np.cos(an),yl+rr*np.sin(an),sg,1.5/0.263)
            if cc: hi.append(cc[2]/sd)
        hi=np.array(hi); r['control_frac_ge_sn']=float((hi>=r['sn']).mean()); r['control_frac_ge_5']=float((hi>=5).mean())
    xi,yi=int(round(xl)),int(round(yl)); np.savez_compressed('cut/%s.npz'%tag,sn=(G/sd)[yi-45:yi+46,xi-45:xi+46].astype('f4'),im=s[yi-45:yi+46,xi-45:xi+46].astype('f4'))
    return r
def one(p):
    name,ra,dec,band=p[0],float(p[1]),float(p[2]),p[3]; L=listing(ra,dec,name); me=[e for e in L if e['expnum']==name]
    if not me: return dict(image=name,status='not in listing',n_list=len(L))
    me=me[0]; lay,cat=stars(ra,dec); near=[(c[5],round(np.hypot((c[0]-ra)*np.cos(np.radians(dec)),c[1]-dec)*3600,2)) for c in cat if np.hypot((c[0]-ra)*np.cos(np.radians(dec)),c[1]-dec)*3600<3]
    r=measure(me,ra,dec,cat,name); r['claimed']=[ra,dec]; r['dr10_catalogue_within_3arcsec']=near; r['cat_layer']=lay; r['n_cat']=len(cat)
    # other nights: same place, other exposures at least 0.5 day away, same band first, up to 3
    oth=sorted([e for e in L if abs(e['mjd']-me['mjd'])>0.5 and 100<e['x']<1948 and 100<e['y']<3996],key=lambda e:(e['filt']!=me['filt'],-e['exptime']))[:3]; r['others']=[]
    for e in oth:
        q=measure(e,r.get('ra',ra),r.get('dec',dec),cat,name+'_other_'+e['name']) if True else None
        r['others'].append({k:q.get(k) for k in ('status','image','filt','exptime','mjd_mid','fwhm_arcsec','sn_at_place','sn','dE','dN','bad_frac','n_tie','depth5')})
    print(json.dumps(r),flush=True); return r
if __name__=='__main__':
    with ThreadPoolExecutor(3) as ex: out=list(ex.map(one,P))
    json.dump(out,open('cut.json','w'),indent=1)
