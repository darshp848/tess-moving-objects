import sys,requests,json,time,os
from concurrent.futures import ThreadPoolExecutor
D=sys.argv[1]; H={'User-Agent':'python-astro-client/1.0'}
F={'960161-S26':(149.058,-22.119),'289885-N19':(163.685,-4.601),'414278-N14':(162.156,-6.748),'420185-N1':(161.66,-6.656),'1320908-N18':(351.68,-19.073),'862902-N3':(150.584,-15.198),'286349-S5':(164.201,-4.695),'193623-N20':(164.405,-2.388),'cfht':(134.8687,-3.8193)}
L={r['id']:r for r in json.load(open(sys.argv[2]))}
def get(fn,f):
    if os.path.exists(fn): return
    for i in range(6):
        try:
            r=f(); r.raise_for_status(); open(fn,'wb').write(r.content); print('ok',fn.split('/')[-1],len(r.content),flush=True); return
        except Exception as e: print('retry',fn.split('/')[-1],str(e)[:80],flush=True); time.sleep(6*(i+1))
def gaia(k):
    a,d=F[k]; R=0.1 if k=='cfht' else 0.25
    q=f"SELECT source_id,ra,dec,pmra,pmdec,parallax,phot_g_mean_mag,ref_epoch FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({a},{d},{R}))"
    get(f'{D}/gaia-{k}.csv',lambda:requests.post('https://gea.esac.esa.int/tap-server/tap/sync',data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),headers=H,timeout=90))
def ps(k):
    a,d=F[k]
    get(f'{D}/ps-{k}.csv',lambda:requests.get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv',params={'ra':a,'dec':d,'radius':0.08,'nDetections.gte':6,'columns':'[raMean,decMean,gMeanPSFMag,rMeanPSFMag,iMeanPSFMag,zMeanPSFMag,rMeanKronMag,iMeanKronMag]','pagesize':20000},headers=H,timeout=90))
def st(k):
    r=L[k]
    get(f'{D}/stack-{k}.fits',lambda:requests.get('https://www.legacysurvey.org/viewer/fits-cutout',params=dict(ra=r['ra_deg'],dec=r['dec_deg'],layer='ls-dr10',pixscale=0.262,bands='griz',size=200),headers=H,timeout=120))
with ThreadPoolExecutor(3) as e, ThreadPoolExecutor(3) as e2, ThreadPoolExecutor(2) as e3:
    list(e.map(gaia,F)) if 0 else [e.submit(gaia,k) for k in F]; [e2.submit(ps,k) for k in F]
    [e3.submit(st,k) for k in L if k not in('M13','M22','M27','M29','M12','M21','M30')]
