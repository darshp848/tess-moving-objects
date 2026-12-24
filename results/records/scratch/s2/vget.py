import json,os,requests,time; from concurrent.futures import ThreadPoolExecutor; from astropy.io import fits; import numpy as np,warnings; warnings.filterwarnings('ignore')
L=[r['Image'][:29] for r in json.load(open('ssall.json')) if 'VST' in r['Telescope/Instrument']]
def one(n):
    o='vst/'+n[6:].replace(':','')+'.npz'
    if os.path.exists(o): return n,'have'
    t='vst/'+n[6:].replace(':','')+'.fz'
    for k in range(5):
        try:
            with requests.get('https://dataportal.eso.org/dataPortal/file/'+n,stream=True,timeout=(15,60)) as r:
                r.raise_for_status()
                with open(t,'wb') as f:
                    for c in r.iter_content(1<<20): f.write(c)
            h=fits.open(t); x=h['ESO_CCD_#72']; a=x.data[2300:4200].astype('f4'); np.savez(o,a=a,hdr=x.header.tostring(sep='\n'),mjd=h[0].header['MJD-OBS'],ra=h[0].header['RA'],dec=h[0].header['DEC'],exp=h[0].header['EXPTIME'],y0=2300); h.close(); os.remove(t); return n,'ok'
        except Exception as e: er=type(e).__name__; time.sleep(3)
    return n,er
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(one,L): print(*r,flush=True)
