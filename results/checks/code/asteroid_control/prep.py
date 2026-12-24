"""Step 1d, no pixels: per chip the Gaia DR3 stars (ESA) and Legacy DR10 sources (viewer catalogue). Usage: prep.py WORKDIR"""
import sys,json,os,time,io,re,requests,numpy as np,warnings; warnings.filterwarnings('ignore'); from astropy.table import Table
sys.path.insert(0,'/home/user/tess-moving-objects/results/followup/code/peak3_final'); from tap import tap; from ccds import pg; from concurrent.futures import ThreadPoolExecutor
W=sys.argv[1]; H={'User-Agent':'python-astro-client/1.0'}; C=json.load(open(W+'/dat/cand.json')); K=sorted({(c['image'],c['expnum'],c['chip']) for c in C if c.get('jpl')})
def rt(f,n=4):
    for i in range(n):
        try: return f()
        except Exception as e: q=repr(e)[:200]; time.sleep(3*(i+1))
    print('FAILED',q,flush=True)
def job(a):
    kind,(im,e,c)=a; k=f'{im}_{c}'; f=W+f'/dat/{kind}_{k}.json'
    if os.path.exists(f): return
    r,d=CEN[(e,c)]
    if kind=='gaia':
        L=rt(lambda:tap(f"SELECT source_id,ra,dec,ra_error,dec_error,pmra,pmdec,pmra_error,pmdec_error,parallax,ruwe,phot_g_mean_mag,bp_rp FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({r:.4f},{d:.4f},0.2))",'https://gea.esac.esa.int/tap-server/tap/sync',60))
    else:
        L=[]; dr=.165/np.cos(np.radians(d))
        for i in range(2):
            b=rt(lambda:requests.get('https://www.legacysurvey.org/viewer/ls-dr10/cat.fits',params=dict(ralo=r-dr+i*dr,rahi=r+i*dr,declo=d-.085,dechi=d+.085),headers=H,timeout=(15,60)).content)
            T=rt(lambda:Table.read(io.BytesIO(b)),1)
            if T is None: return
            for t in T: L.append({n:str(t[n]).strip() for n in ('ra','dec','type','flux_g','flux_r','flux_i','flux_z','flux_ivar_g','flux_ivar_r','flux_ivar_i','flux_ivar_z') if n in T.colnames})
    if L: json.dump(L,open(f,'w'))
with ThreadPoolExecutor(4) as x: R=list(x.map(pg,[(e,c,'ls-dr11' if e==1285454 else 'ls-dr10') for _,e,c in K]))
CEN={(r[0],r[1]):(r[2],r[3]) for r in R if r[2]}; print('chips',len(K),'no page',[r for r in R if not r[2]]); json.dump([list(k)+list(v) for k,v in CEN.items()],open(W+'/dat/cen.json','w'))
K=[k for k in K if (k[1],k[2]) in CEN]
with ThreadPoolExecutor(4) as g, ThreadPoolExecutor(4) as l: a=[g.submit(job,('gaia',k)) for k in K]+[l.submit(job,('lsall',k)) for k in K]; [q.result() for q in a]
for k in K: print(k,*(len(json.load(open(f))) if os.path.exists(f:=W+f'/dat/{q}_{k[0]}_{k[2]}.json') else None for q in('gaia','lsall')))
