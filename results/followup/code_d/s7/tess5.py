"""Places of the ground-based orbit in every TESS sector (headers only), and in Sector 7 against the peak."""
from fit import *
o,s=pickle.load(open(D+'fit5.pkl','rb')); Q=orbit.pack(fr,s[:1000],np.zeros(1000)); S2=dict(S,bary=Q['bary'],jd=Q['jd'],el=Q['el'],delta=Q['delta'],V=22.8)
for r in orbit.predict(S2,sectors=[7,34,45,46,61,71,72,88,99],V=22.8,log=None): print({k:r[k] for k in ('sector','cam','ccd','btjd','frac','x','y','rate','V','ra','dec')})
O=orbit.Orbits(Q['bary'],Q['jd'],T7-40,T7+1600,h=4.)
import warnings
for sec,c in ((7,(1,3)),(34,(1,4)),(61,(1,4)),(88,(1,4)),(88,(1,3))):
    H=orbit.headers(sec,(c[0],),(c[1],)); q=H[c]; w=known.wcs_of(q); ob=known.tess(sec); tm=(q['t0']+q['t1'])/2; tm=1503.8926683 if sec==7 else tm; g=lambda t:known.sky2pix(w,*known.unit2sky(O.seen(t+2457000,np.asarray(ob(t)).ravel())[0])); x,y=g(tm); X,Y=g(tm+1); X0,Y0=g(tm-1); print('S',sec,c,'t',round(tm,2),'x %.2f +- %.2f y %.2f +- %.2f'%(np.median(x),x.std(),np.median(y),y.std()),'vx %.3f vy %.3f'%(np.median(X-X0)/2,np.median(Y-Y0)/2),'at start and end of the sector',[tuple(round(float(np.median(v)),0) for v in g(t)) for t in (q['t0'],q['t1'])])
print('peak: x 1665.99 y 1976.85 vx 3.771 vy 0.088')
