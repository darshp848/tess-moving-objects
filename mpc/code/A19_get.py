"""A19: Gaia DR3, Pan-STARRS DR2, Legacy DR10 catalogue cones and the extra chips for the 'other nights' test."""
import requests,gzip,os,time,sys
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits
from astropy.wcs import WCS
B='/tmp/claude-0/-home-user-tess-moving-objects/eb3d66f4-f3df-5eb1-803c-7004fc967ec0/scratchpad/'
s=requests.Session(); s.headers['User-Agent']='astro-research-client/1.0'
OWN=['729408-S13','729409-S13','729420-S1','729421-S1','815947-S18','816646-N2','817040-N27','817041-S25','823875-S15','928666-N15']
OTH={'M':['816219-N16','817033-S16','928662-S16','992169-N16','815950-S13','823888-S13'],
 'J26':['729417-S18','826564-N3','826579-S25','928668-S25','1261321-S18','930917-N3'],
 'J28':['729417-S18','826564-N2','928663-N28','928668-S25','930917-N2'],
 'J29':['729417-S18','826564-N2','928663-N27','928668-S25','930917-N2'],
 'F':['729417-S15','817040-N25','826554-S28','928663-N25','930915-N5','933080-N25','967872-S24'],
 'Y':['618320-S29','618321-N23','622705-N23','817013-N15','815917-N15','963098-N15']}
def dl(a):
  c,k=a; fn=f'{B}first/A19/oth/decam-{c}.{k}.fits'
  if os.path.exists(fn): return c,k,'have'
  for y in ('ls-dr10','ls-dr11'):
    for t in range(3):
      try:
        r=s.get(f'https://www.legacysurvey.org/viewer/{k}-data/{y}/decam-{c}',timeout=90)
        if r.status_code==200 and len(r.content)>5000:
          b=r.content; b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b
          if b[:6]==b'SIMPLE': open(fn,'wb').write(b); return c,k,y
        if r.status_code==503: time.sleep(10); continue
        break
      except Exception as e: time.sleep(4)
  return c,k,'FAIL'
def cat(p):
  c=p[p.index('decam-')+6:p.index('.image')]; h=fits.open(p)[-1].header; w=WCS(h); ra,de=map(float,w.all_pix2world(1023,2047,0)); m=[]
  fn=B+f'first/A19/cat/gaia_{c}.csv'
  if c in OWN and not os.path.exists(fn):
    q=f"select source_id,ra,dec,ra_error,dec_error,pmra,pmdec,phot_g_mean_mag,bp_rp,ruwe from gaiadr3.gaia_source where 1=contains(point('ICRS',ra,dec),circle('ICRS',{ra:.5f},{de:.5f},0.175)) and phot_g_mean_mag<20.8"
    for t in range(4):
      try:
        r=s.post('https://gea.esac.esa.int/tap-server/tap/sync',data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),timeout=90)
        if r.ok and r.text.startswith('source_id'): open(fn,'w').write(r.text); m.append(r.text.count('\n')); break
        m.append(r.status_code)
      except Exception as e: m.append(str(e)[:60])
      time.sleep(5)
  fn=B+f'first/A19/cat/ps_{c}.csv'
  if not os.path.exists(fn):
    for t in range(4):
      try:
        r=s.get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv',params={'ra':f'{ra:.5f}','dec':f'{de:.5f}','radius':0.17,'nDetections.gte':3,'rMeanPSFMag.lt':21.3,'rMeanPSFMag.gt':10,'pagesize':20000,'columns':'[raMean,decMean,gMeanPSFMag,rMeanPSFMag,iMeanPSFMag,zMeanPSFMag,rMeanKronMag,iMeanKronMag,gMeanPSFMagErr,rMeanPSFMagErr]'},timeout=120)
        if r.ok and 'raMean' in r.text[:200]: open(fn,'w').write(r.text); m.append(r.text.count('\n')); break
        m.append((r.status_code,r.text[:80]))
      except Exception as e: m.append(str(e)[:60])
      time.sleep(8)
  return c,ra,de,m
if __name__=='__main__':
  os.makedirs('cat',exist_ok=True); os.makedirs('oth',exist_ok=True)
  for n,(ra,de) in dict(M=(155.104,-13.687),J26=(154.6395,-16.4872),J28=(154.562,-16.4943),J29=(154.521,-16.4974),F=(153.7053,-16.4908),Y=(151.7248,-19.2609)).items():
    r=s.get('https://www.legacysurvey.org/viewer/ls-dr10/cat.fits',params=dict(ralo=ra-.012,rahi=ra+.012,declo=de-.012,dechi=de+.012),timeout=60); print('ls',n,r.status_code,len(r.content)); open(f'cat/ls_{n}.fits','wb').write(r.content)
  import glob
  C=sorted({c for v in OTH.values() for c in v})
  with ThreadPoolExecutor(2) as ex:
    f=[ex.submit(cat,B+f'img/decam-{c}.image.fits') for c in OWN]; 
    for r in ex.map(dl,[(c,k) for c in C for k in ('image','dq')]): print(*r,flush=True)
    for x in f: print(*x.result(),flush=True)
    for r in ex.map(cat,sorted(glob.glob('oth/*.image.fits'))): print(*r,flush=True)
  print('DONE')
