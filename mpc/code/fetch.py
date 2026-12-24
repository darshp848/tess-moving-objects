"""Shared downloads for both codes (images and catalogs only, no measurement). At most 4 requests at once, waits after an error.
list_exposures(ra,dec) -> all exposures of the Legacy viewer at a place; ccd(lay,id) -> paths of image, mask (dq), inverse variance (iv); gaia(ra,dec) -> Gaia DR3 csv; ps1(ra,dec) -> Pan-STARRS DR2 mean csv; ls(ra,dec) -> DR10 catalog fits around the place."""
import os,re,time,gzip,requests,threading,json
D=os.environ.get('MPC_CACHE','/tmp/claude-0/-home-user-tess-moving-objects/9f1c2d28-8160-5fbe-9d25-ed8c7c040e80/scratchpad/shared/img/'); os.makedirs(D,exist_ok=True)
H={'User-Agent':'python-astro-client/1.0'}; V='https://www.legacysurvey.org/viewer/'; SEM=threading.Semaphore(4)
RX=re.compile(r'CCD (\S+) (\S+) (\d+) (\w+) , ([\d.]+) sec \(x,y ~ (-?\d+),(-?\d+)\).*?(c4d_\d{6}_\d{6}\w*).*?MJD ([\d.]+)')
def get(u,p=None,t=150,n=4,post=None):
    e=None
    for k in range(n):
        try:
            with SEM: r=requests.post(u,data=post,headers=H,timeout=(20,t)) if post else requests.get(u,params=p,headers=H,timeout=(20,t))
            if r.status_code==200: return r
            e=f'HTTP {r.status_code} {r.text[:150]}'
            if r.status_code in(400,404,500): n=min(n,2)
        except Exception as x: e=repr(x)[:200]
        if k<n-1: time.sleep(4+8*k)
    raise RuntimeError(e)
def save(f,b):
    b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b; t=f+'.%d.tmp'%threading.get_ident(); open(t,'wb').write(b); os.replace(t,f); return f
def list_exposures(ra,dec,layers=('ls-dr10','ls-dr11','ls-dr9')):
    f=D+'list_%.4f_%.4f.json'%(ra,dec)
    if os.path.exists(f): return json.load(open(f))
    L={};bad=[]
    for lay in layers:
        try: r=get(V+'exposures/',dict(ra='%.5f'%ra,dec='%.5f'%dec,layer=lay),90)
        except RuntimeError as e: bad.append((lay,str(e)[:60])); continue
        s=re.sub(r'\s+',' ',re.sub('<[^>]*>',' ',r.text))
        for m in RX.finditer(s):
            g=m.groups(); L.setdefault(g[7][:17],dict(name=g[7][:17],filt=g[1],expnum=int(g[2]),ccd=g[3],exptime=float(g[4]),x=int(g[5]),y=int(g[6]),mjd=float(g[8]),lay=lay,id=f'decam-{g[2]}-{g[3]}'))
    L=list(L.values())
    if not bad or L: json.dump(L,open(f,'w'))
    if bad: print('list',ra,dec,'layers without answer',bad,flush=True)
    return L
def ccd(lay,i,kinds=('image','dq','iv')):
    o=[]
    for k in kinds:
        f=D+f'{i}_{k}.fits'
        if not os.path.exists(f): save(f,get(V+f'{k}-data/{lay}/{i}',None,240).content)
        o.append(f)
    return o
def gaia(ra,dec,rad=.33):
    f=D+'gaia_%.2f_%.2f.csv'%(ra,dec)
    if not os.path.exists(f):
        q=f"SELECT source_id,ra,dec,ra_error,dec_error,pmra,pmdec,pmra_error,pmdec_error,parallax,ruwe,phot_g_mean_mag,bp_rp FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({ra:.4f},{dec:.4f},{rad}))"
        save(f,get('https://gea.esac.esa.int/tap-server/tap/sync',post=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q,MAXREC=500000)).content)
    return f
def ps1(ra,dec,rad=.3):
    f=D+'ps1_%.2f_%.2f.csv'%(ra,dec)
    if not os.path.exists(f):
        c='raMean,decMean,nDetections,qualityFlag,'+','.join(f'{x}MeanPSFMag,{x}MeanPSFMagErr,{x}MeanPSFMagNpt,{x}MeanKronMag' for x in 'griz')
        save(f,get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv',{'ra':ra,'dec':dec,'radius':rad,'nDetections.gte':8,'rMeanPSFMag.lt':21,'rMeanPSFMag.gt':14,'pagesize':20000,'columns':'['+c+']'}).content)
    return f
def ls(ra,dec,r=.03):
    import math; f=D+'ls_%.4f_%.4f.fits'%(ra,dec); c=math.cos(math.radians(dec))
    if not os.path.exists(f): save(f,get(V+'ls-dr10/cat.fits',dict(ralo='%.5f'%(ra-r/c),rahi='%.5f'%(ra+r/c),declo='%.5f'%(dec-r),dechi='%.5f'%(dec+r))).content)
    return f
