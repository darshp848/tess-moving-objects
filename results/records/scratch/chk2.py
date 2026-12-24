import sys,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
from search.known import *
from search.load import ls as l2
from concurrent.futures import ThreadPoolExecutor
# image check: bright asteroids in one frame minus frames 1 day earlier/later
s,c,d=19,1,4; K=load_known(s,c,d); days=sector_days()[s]
def img(k):
    raw=get(S3+k,headers={'Range':'bytes=0-17999999'}).content
    with fits.open(io.BytesIO(raw),lazy_load_hdus=True) as h: H=h[1].header; return (H['TSTART']+H['TSTOP'])/2,h[1].data[:2048,44:2092].astype('f4'),H['DQUALITY']
D=[days[5],days[6],days[7]]; F=[]
for q in D:
    k=[k for k in ls(f'{q}{c}-{d}/') if k.endswith('ffic.fits')]; F.append(img(k[24]))
print([f[0] for f in F],[f[2] for f in F])
t=F[1][0]; I=F[1][1]-(F[0][1]+F[2][1])/2
R=[]
for z in sorted(K,key=lambda z:z['V'])[:60]:
    # local line only is crude for fast objects; recompute exactly
    x=z['x']+z['vx']*(t-z['btjd_mid']); y=z['y']+z['vy']*(t-z['btjd_mid']); R.append((z['desig'],z['V'],x,y,z['rate_px_day']))
# exact positions from Horizons for the brightest 25
for g in R[:25]:
    A=horizons(g[0],False,t-1,t+1,'6h')
    if A is None: continue
    n=sky2unit(A[1],A[2]); tb=A[0]+(tess(s)(A[0]).T*n).sum(0)/CLIGHT; X,Y=sky2pix(wcs_of(field(s,c,d)),A[1],A[2])
    x,y=CubicSpline(tb,X)(t),CubicSpline(tb,Y)(t); i,j=int(round(float(y))),int(round(float(x)))
    if not(6<i<2041 and 6<j<2041): continue
    b=I[i-3:i+4,j-3:j+4]-np.median(I[i-6:i+7,j-6:j+7]); yy,xx=np.mgrid[i-3:i+4,j-3:j+4]; w=np.where(b>.2*b.max(),b,0)
    print(g[0],g[1],'line err %.2f'%np.hypot(g[2]-x,g[3]-y),'pred %.2f %.2f'%(x,y),'centroid-pred %.2f %.2f'%((w*xx).sum()/w.sum()-x,(w*yy).sum()/w.sum()-y),'peak %.0f'%b.max())
