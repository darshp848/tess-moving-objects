"""Do stars at the high-x edge of these chips show the same shift as the object on S13? Gaia / Pan-STARRS stars minus the chip tie, by distance from the edge."""
import A19_measure as M,numpy as np,pandas as pd,json,glob
from scipy.optimize import least_squares
A=[]
for a in M.L:
  c=a[1]; s=M.Im(M.B+f'img/decam-{c}.image.fits'); s.gaia(f'cat/gaia_{c}.csv'); x,y=map(float,s.w.all_world2pix(a[3],a[4],0)); s.psf(x,y); s.tie(x,y); G=s.gx; r=s.tr
  g=pd.read_csv(f'cat/gaia_{c}.csv'); g=g[np.isfinite(g.pmra)]; dt=s.yr-2016; X,Y=s.w.all_world2pix((g.ra+g.pmra*dt/3.6e6/np.cos(np.radians(g.dec))).values,(g.dec+g.pmdec*dt/3.6e6).values,0,quiet=True); m=g.phot_g_mean_mag.values
  k=(X>1950)&(X<2039)&(Y>12)&(Y<4080)&(m<20.3)&(m>16.3)
  for px,py,mm in zip(X[k]+s.c0[0],Y[k]+s.c0[1],m[k]):
    st=M.stamp(s.a,px,py,5)
    if st is None: continue
    d,xx,yy=M.stamp(s.a,min(px,2045-8.4),py,8); q=xx<=2036
    f=lambda p:((p[0]*100*M.moff(xx-p[1]-px,yy-p[2]-py,s.q,s.beta)+p[3]-d)/s.rms)[q]
    p=least_squares(f,[s.rms,0,0,0],method='lm').x
    if p[0]*100>40*s.rms and abs(p[1])<4 and abs(p[2])<2: J=M.shift_east_north(s,px,py,0,0); e=J@p[1:3]; A.append((c,px,p[1]*s.scale,p[2]*s.scale,e[0],e[1],mm))
D=pd.DataFrame(A,columns='chip x dx dy dE dN g'.split()); D.to_csv('edge.csv',index=False)
D['bin']=pd.cut(D.x,[1950,1990,2010,2020,2026,2031,2034,2039]); print(D.groupby('bin',observed=True)[['dx','dy','dN']].agg(['median','std','count']).round(3).to_string()); print(D[D.x>2026].to_string()); print(D[(D.chip.str.startswith('72940'))&(D.x>2010)].to_string())
