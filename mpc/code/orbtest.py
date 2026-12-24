import sys; sys.path.insert(0,'.'); import orb,numpy as np,urllib.request,urllib.parse,re
def hz(cmd,mjds,c='W84',q='1'):
  tl=' '.join(f"'{m+2400000.5:.8f}'" for m in mjds)
  p=dict(format='text',COMMAND=f"'{cmd}'",OBJ_DATA="'NO'",MAKE_EPHEM="'YES'",EPHEM_TYPE="'OBSERVER'",CENTER=f"'{c}@399'",TLIST=tl,TLIST_TYPE="'JD'",TIME_TYPE="'UT'",QUANTITIES=f"'{q}'",ANG_FORMAT="'DEG'",CSV_FORMAT="'YES'",EXTRA_PREC="'YES'")
  t=urllib.request.urlopen('https://ssd.jpl.nasa.gov/api/horizons.api?'+urllib.parse.urlencode(p),timeout=60).read().decode()
  if '$$SOE' not in t: raise RuntimeError(t[-400:])
  return [l.split(',') for l in t.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()]
if __name__=='__main__':
  from astropy.coordinates import EarthLocation
  M=[58189.2,58189.27,58509.34,58511.16,58512.12,58530.1,58880.36]
  r=hz('DES=2008 KV42;',M); rows=[(m,float(x[3]),float(x[4]),0.05) for m,x in zip(M,r)]
  F=orb.Fit(orb.decam_obs(rows),2458530.5); X,c=F.best(dists=(20,30,40)); print(F.tries,'chi2',c); print(orb.elements(X,2458530.5)); R=F.res(X); print(np.round(R[1],4),np.round(R[2],4))
