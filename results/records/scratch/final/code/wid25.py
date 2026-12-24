# width of the 2025 source: PSF broadened by a Gaussian of free width; same for stars, and for copies at the same flux
import numpy as np; import edge25 as E; from edge25 import *; from scipy.ndimage import gaussian_filter,shift
yy,xx=np.mgrid[-12:13,-12:13]
def mom(x,y):
    d,v,X,Y=F.cut(x,y); s=1.5*f/2.355; dx,dy=xx-(x-X),yy-(y-Y); w=np.exp(-(dx**2+dy**2)/(2*s*s)); t=(d*w).sum(); return np.sqrt(max((d*w*(dx**2+dy**2)).sum()/t/2,0)) if t>0 else np.nan
print('source width',mom(xt,yt)); st=[mom(a,b) for a,b in R[:,2:4]]; print('stars',np.nanmedian(st))
W=[]
for _ in range(1500):
    if len(W)>=200: break
    xi,yi=xt+rng.uniform(-6,6),rng.uniform(40,4050); 
    if abs(yi-yt)<30: continue
    X,Y=int(np.floor(xi+.5)),int(np.floor(yi+.5)); c,iv,_,_=F.cut(xi,yi)
    if (iv<=0).any() or gaussian_filter(c,1.4).max()*np.sqrt(4*np.pi)*1.4*np.sqrt(F.ivm)>5: continue
    sl=np.s_[Y-12:Y+13,X-12:X+13]; sv=F.a[sl].copy(); F.a[sl]+=np.clip(P.at(xi-X,yi-Y),0,None)*r['flux']; q=B.psffit(F,P,xi,yi); W.append(mom(q[0],q[1])); F.a[sl]=sv
print('copies: 16, 50, 84 percent',np.nanpercentile(W,[2.5,16,50,84,97.5]).round(2))
import json; print('snr exact',json.load(open(D+'dat/inj.json'))[K]['snr'])
