"""S13 chip of 12 March 2018: the object lies on the masked edge strip. Columns >= 2037 sit 15 to 22 counts low. Fit again without these columns (not reported)."""
import A19_measure as M,numpy as np,json
from scipy.optimize import least_squares
out={}
for c in ('729408-S13','729409-S13'):
  s=M.Im(M.B+f'img/decam-{c}.image.fits'); s.gaia(M.W+f'cat/gaia_{c}.csv'); m=json.load(open(f'm_{c}.json')); s.psf(m['x'],m['y']); s.tie(m['x'],m['y'])
  def fit(a,x,y,cut=2036,width=False):
    d,xx,yy=M.stamp(a,x,y,8); k=xx<=cut
    def f(p): 
      q=s.q*np.exp(-2*p[4]) if width else s.q
      return ((p[0]*100*M.moff(xx-p[1]-x,yy-p[2]-y,q,s.beta)+p[3]-d)/s.rms)[k]
    r=least_squares(f,[m['flux']/100,0,0,0]+([0.] if width else []),method='lm'); p=r.x; return p[0]*100,x+p[1],y+p[2],2*r.cost/(k.sum()-len(p)),(np.exp(p[4]) if width else 1)
  r=fit(s.a,m['x'],m['y']); r=fit(s.a,r[1],r[2]); w=fit(s.a,r[1],r[2],width=True); ra,de=s.sky(r[1],r[2]); rng=np.random.default_rng(1); T=[]; J=M.shift_east_north(s,r[1],r[2],0,0)
  for y0 in rng.uniform(100,3990,400):
    x0=r[1]; 
    if s.tree.query([x0,y0])[0]<11 if hasattr(s,'tree') else False: continue
    h=10; iy,ix=int(round(y0)),int(round(x0)); sl=(slice(iy-h,iy+h+1),slice(ix-h,ix+h+1)); keep=s.a[sl].copy(); yy,xx=np.mgrid[sl]
    if not hasattr(s,'tree'): s.blanks(x0,y0,n=1)
    s.a[sl]=keep+r[0]*M.moff(xx-x0,yy-y0,s.q,s.beta)
    try: t=fit(s.a,x0,y0); T.append(np.r_[J@[t[1]-x0,t[2]-y0],t[0]/r[0]])
    except Exception: pass
    s.a[sl]=keep
  T=np.array(T); e=1.4826*np.median(abs(T-np.median(T,0)),0); out[c]=dict(ra=ra,dec=de,x=r[1],y=r[2],cent_err=e[:2].tolist(),sn=float(1/e[2]),width=float(w[4]),chi2=float(r[3]),mjd=m['mjd'],mag=(m['phot']['zp']-2.5*np.log10(r[0]))); print(c,out[c],len(T))
json.dump(out,open('maskfit.json','w'),indent=1)
