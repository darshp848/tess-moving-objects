import A19_measure as M,numpy as np,pandas as pd,glob,A19_others as O  # only frame()
from scipy.optimize import least_squares
A=[]
for p in sorted(glob.glob('oth/*.image.fits')):
  c=p[10:-11]
  try:
    s=M.Im(p); O.frame(s,c,*map(float,s.w.all_pix2world(1800,2047,0))); g=pd.read_csv(f'cat/ps_{c}.csv').replace(-999.,np.nan); m=g.rMeanPSFMag; g=g[(m>16.5)&(m<20.5)&(abs(m-g.rMeanKronMag+.07)<.1)]
    X,Y=s.w.all_world2pix(g.raMean.values,g.decMean.values,0,quiet=True); k=(X>1980)&(X<2039)&(Y>12)&(Y<4080)
    for px,py in zip(X[k]+s.c0[0],Y[k]+s.c0[1]):
      t=M.stamp(s.a,min(px,2036.4),py,8)
      if t is None: continue
      d,xx,yy=t; q=xx<=2036; r=least_squares(lambda p:((p[0]*100*M.moff(xx-p[1]-px,yy-p[2]-py,s.q,s.beta)+p[3]-d)/s.rms)[q],[s.rms,0,0,0],method='lm').x
      if r[0]*100>40*s.rms and abs(r[1])<3 and abs(r[2])<1.5: A.append((c,px,r[1]*s.scale,r[2]*s.scale))
  except Exception as e: print(c,repr(e)[:80])
D=pd.DataFrame(A,columns=['chip','x','dx','dy']); D['bin']=pd.cut(D.x,[1980,2000,2015,2022,2026,2030,2033,2036,2039]); print(D.groupby('bin',observed=True)[['dx','dy']].agg(['median','std','count']).round(3).to_string())
