import json,os,re,time,requests,sys,shutil; from concurrent.futures import ThreadPoolExecutor
from tap import tap,H; D='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/final/'
from measA import LIST,V2
P={k:(V2[k]['ra_deg'],V2[k]['dec_deg']) for k,_ in LIST}; P['250601_032153']=(204.16135,20.27345); K='250601_032153'
def rt(f,n=4):
    for i in range(n):
        try: return f()
        except Exception as e: print(repr(e)[:150],flush=True); time.sleep(6)
def ps(k):
    f=D+f'dat/ps_{k}.json'; r,d=P[k]
    if os.path.exists(f): return
    c='raMean,decMean,nDetections,qualityFlag,'+','.join(f'{x}MeanPSFMag,{x}MeanPSFMagErr,{x}MeanPSFMagNpt,{x}MeanKronMag' for x in 'griz')
    import csv,io
    def g():
        q=requests.get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv',params={'ra':r,'dec':d,'radius':.3,'nDetections.gte':8,'rMeanPSFMag.lt':21,'rMeanPSFMag.gt':14,'pagesize':20000,'columns':'['+c+']'},headers=H,timeout=(15,200)); q.raise_for_status(); return list(csv.DictReader(io.StringIO(q.text)))
    L=rt(g)
    if L: json.dump(L,open(f,'w')); print(k,'ps1',len(L),flush=True)
def img(a):
    kind,t=a; f=D+f'img/{kind}_{t}.fits'
    if os.path.exists(f): return
    l='ls-dr11' if t=='1285454-N21' else 'ls-dr10'
    def g():
        r=requests.get(f"https://www.legacysurvey.org/viewer/{'image' if kind=='im' else kind}-data/{l}/decam-{t}",headers=H,timeout=(15,150)); r.raise_for_status(); open(f,'wb').write(r.content)
    rt(g)
def cat():
    r,d=P[K]; f=D+f'dat/gaia_{K}.json'
    if not os.path.exists(f):
        L=rt(lambda:tap(f"SELECT source_id,ra,dec,ra_error,dec_error,pmra,pmdec,pmra_error,pmdec_error,parallax,ruwe,phot_g_mean_mag,bp_rp FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({r:.4f},{d:.4f},0.33))",'https://gea.esac.esa.int/tap-server/tap/sync',120)); json.dump(L,open(f,'w')); print('gaia',len(L),flush=True)
    f=D+f'dat/ls_{K}.json'
    if not os.path.exists(f):
        from astropy.table import Table; import io; import numpy as np; L=[]
        for i in range(-2,2):
            for j in range(-2,2):
                b=rt(lambda:requests.get('https://www.legacysurvey.org/viewer/ls-dr10/cat.fits',params=dict(ralo=r+i*.14/.938,rahi=r+(i+1)*.14/.938,declo=d+j*.14,dechi=d+(j+1)*.14),headers=H,timeout=(15,120)).content); T=Table.read(io.BytesIO(b))
                for t in T:
                    if str(t['type']).strip()=='PSF' and t['flux_r']>5: L.append({n:str(t[n]).strip() for n in ('ra','dec','type','flux_g','flux_r','flux_i','flux_z','fracflux_g','fracflux_r','fracflux_i','fracflux_z') if n in T.colnames})
        json.dump(L,open(f,'w')); print('ls viewer',len(L),L[:1],flush=True)
for k,t in LIST:
    if not os.path.exists(D+f'img/im_{t}.fits'): shutil.copy(f'/home/user/review2/dl/decam-{t}.fits',D+f'img/im_{t}.fits')
with ThreadPoolExecutor(4) as ex:
    j=[ex.submit(cat)]+[ex.submit(ps,k) for k in P]; [x.result() for x in j]
    list(ex.map(img,[(q,t) for _,t in LIST for q in('dq','iv')]))
r,d=P[K]; S={}
for l in ('ls-dr10','ls-dr11'):
    t=rt(lambda:requests.get('https://www.legacysurvey.org/viewer/exposures/',params=dict(ra=r,dec=d,layer=l),headers=H,timeout=60).text)
    for m in re.finditer(r'ccd/ls-dr1[01][^/]*/(decam-(\d+)-(\w+))\.xhtml[^"]*">decam (\w) \d+ \w+</a>, ([\d.]+) sec \(x,y ~ (\d+),(\d+)\).*?(c4d_\d{6}_\d{6})',t,re.S): S.setdefault(m.group(1)[6:],[m.group(4),float(m.group(5)),m.group(8),l])
json.dump(S,open(D+'dat/other25.json','w')); [print(a,b) for a,b in S.items()]
