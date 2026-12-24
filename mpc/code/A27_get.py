"""Fetch: viewer exposure lists, Gaia, PS1, Legacy catalog for the 11 night places + per chip."""
import json,re,requests,time,os,numpy as np
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits; from astropy.wcs import WCS
import warnings; warnings.filterwarnings('ignore')
R='./'
S=requests.Session(); S.headers['User-Agent']='astro-research-client/1.0'
P=json.load(open(R+'r/s0003_1_1_2023_1984_orbit.json'))['positions']
J=[(p['image'],p['chip'],p['ra'],p['dec']) for p in P]+[(f'cfht_{o}',f'cfht_{o}',16.07077,-13.89572) for o in (2165634,2165635,2165636)]
def g(u,**k):
  for a in range(5):
    try:
      r=S.get(u,timeout=90,**k)
      if r.status_code==200: return r
      print(u[:60],r.status_code,flush=True)
    except Exception as e: print(repr(e)[:90],flush=True)
    time.sleep(4*(a+1))
def ctr(j):
  f=fits.open(R+'img/'+j[1]+('.image' if j[1][0]=='d' else '')+'.fits'); h=f[-1].header; w=WCS(h); a=w.all_pix2world([[h['NAXIS1']/2,h['NAXIS2']/2]],0)[0]; return a
def night(j): return j[0][4:10] if j[0][0:3]=='c4d' else '170825'
def do(j):
  c=ctr(j); fn=f'aux/gaia_{j[1]}.csv'; ex=c
  if not os.path.exists(fn):
    q=f"SELECT source_id,ra,dec,ra_error,dec_error,parallax,pmra,pmdec,phot_g_mean_mag,bp_rp,ruwe FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{c[0]},{c[1]},0.19)) AND phot_g_mean_mag BETWEEN 14 AND 20.7"
    r=g('https://gea.esac.esa.int/tap-server/tap/sync',params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q))
    if r: open(fn,'w').write(r.text)
  return j[1],sum(1 for _ in open(fn)) if os.path.exists(fn) else None
def pl(j):
  n=night(j); fn=f'aux/ps_{n}.csv'; out=[n]
  if not os.path.exists(fn):
    r=g('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv',params=dict(ra=j[2],dec=j[3],radius=0.12,pagesize=50000,**{'nDetections.gte':3,'columns':'[raMean,decMean,nDetections,gMeanPSFMag,rMeanPSFMag,iMeanPSFMag,zMeanPSFMag,gMeanPSFMagErr,rMeanPSFMagErr,iMeanPSFMagErr,zMeanPSFMagErr,gMeanKronMag,rMeanKronMag,iMeanKronMag,zMeanKronMag]'}))
    if r: open(fn,'w').write(r.text)
  out.append(sum(1 for _ in open(fn)) if os.path.exists(fn) else None)
  fn=f'aux/ls_{n}.fits'
  if not os.path.exists(fn):
    h=.012; r=g('https://www.legacysurvey.org/viewer/ls-dr10/cat.fits',params=dict(ralo=j[2]-h,rahi=j[2]+h,declo=j[3]-h,dechi=j[3]+h))
    if r: open(fn,'wb').write(r.content)
  L={}
  for y in ('ls-dr10','ls-dr11'):
    r=g('https://www.legacysurvey.org/viewer/exposures/',params=dict(ra=j[2],dec=j[3],layer=y))
    if r:
      for c,b,i in re.findall(r'/viewer/ccd/%s/(decam-\d+-\w+)[^>]*>decam (\w+) .*?(c4d_\d{6}_\d{6})'%y,r.text): L.setdefault(i,(y,c,b))
  return out,n,L
with ThreadPoolExecutor(3) as ex:
  print(list(ex.map(do,J)))
  N={}; [N.setdefault(night(j),j) for j in J]
  E={}
  for o,n,L in ex.map(pl,N.values()): E[n]=L; print(o,len(L),sorted((k[4:],v[2],v[1][6:]) for k,v in L.items()),flush=True)
json.dump(E,open('aux/exposures.json','w'),indent=0)
