import json,numpy as np,requests,io,gzip; from tap import tap; from matplotlib.path import Path; from astropy.io import fits; from astropy.wcs import WCS
lay={k:np.array(v) for k,v in json.load(open('../dat/layout.json')).items()}
def place(rb,db,ra,de):
    q=np.array([(ra-rb)*np.cos(np.radians(de)),de-db]); o=[]
    for n,v in lay.items():
        p=(v-q)*3600; on=Path(p).contains_point((0,0)); m=min(np.hypot(*(a+np.clip(-(a@(b-a))/((b-a)@(b-a)),0,1)*(b-a))) for a,b in zip(p,np.roll(p,-1,0))); o.append((not on,round(m) if not on else -round(m),n))
    return min(o)
q=tap("SELECT DISTINCT expnum,ra_bore,dec_bore,filter,exptime,mjd_obs FROM ls_dr11.ccds_annotated WHERE mjd_obs BETWEEN 60073.05 AND 60073.12",t=60); q.sort(key=lambda l:float(l['mjd_obs']))
for l in q: print(l,place(float(l['ra_bore']),float(l['dec_bore']),201.849096,21.574721))
r=requests.get('https://www.legacysurvey.org/viewer/image-data/ls-dr10/decam-977061-S25',headers={'User-Agent':'python-astro-client/1.0'},timeout=100); b=r.content; b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b; h=fits.open(io.BytesIO(b)); H0,H1=h[0].header,h[1].header; print({k:H0.get(k) for k in('EXPNUM','DATE-OBS','EXPTIME','FILTER','PROPID')},H1['CRVAL1'],H1['CRVAL2'],H1['FWHM'])
print('2021-03-25 place:',place(H1['CRVAL1'],H1['CRVAL2'],200.015325,22.546686)); open('../img/im_977061-S25.fits','wb').write(b)
w=WCS(H1); print('pixel on S25:',w.all_world2pix(200.015325,22.546686,0,quiet=True))
