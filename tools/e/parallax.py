"""S/N of one track against the assumed distance, with position and mean sky rate free at every distance.
usage: parallax.py DIR COL ROW BTJD DCOL DROW [tag]   (columns as in check.py)
The curve of the path has a part from the Earth's motion and one from TESS's 13.7 day orbit; both scale with 1/distance.
Prints best S/N per distance for: full motion; Earth part only (TESS orbit smoothed out)."""
import sys,json,numpy as np
D=sys.argv[1]; c,r,t,dc,dr=map(float,sys.argv[2:7]); tag=sys.argv[7] if len(sys.argv)>7 else ''; sys.argv=['x',D,'x','--tag',tag]
import search as S
from scipy.ndimage import map_coordinates
from scipy.optimize import minimize
pl=lambda a,b:S.g.all_world2pix(S.w.all_pix2world([[a,b]],0),0)[0]
p0=pl(c,r); vel=pl(c+dc,r+dr)-p0; mid=p0+vel*(S.tm-t); n=S.unit(*mid); tt=S.tt
H=16; N=[];DD=[]; org=[]
base=mid+np.outer(tt,vel)
# patches wide enough for all curves tried
P=30
for k in range(S.NT):
    x0,y0=np.rint(base[k]).astype(int)-P; a=np.zeros((2,2*P+1,2*P+1)); X=slice(max(x0,0),min(x0+2*P+1,S.NG));Y=slice(max(y0,0),min(y0+2*P+1,S.NG))
    if X.stop>X.start and Y.stop>Y.start: a[:,Y.start-y0:Y.stop-y0,X.start-x0:X.stop-x0]=S.M[:,k,Y,X]
    N.append(a[0]);DD.append(a[1]);org.append((x0,y0))
N=np.array(N);DD=np.array(DD);org=np.array(org); K=np.arange(S.NT); ZN=np.sqrt(S.pj['SD'])/S.pj['SN']
def sn(z):
    x=z[:,0]-org[:,0];y=z[:,1]-org[:,1]; ok=(x>0)&(y>0)&(x<2*P-1)&(y<2*P-1)
    if ok.mean()<.9: return 0
    x,y,k=x[ok],y[ok],K[ok]; i=x.astype(int);j=y.astype(int);fx=x-i;fy=y-j; f=lambda A:(A[k,j,i]*(1-fx)+A[k,j,i+1]*fx)*(1-fy)+(A[k,j+1,i]*(1-fx)+A[k,j+1,i+1]*fx)*fy
    return f(N).sum()*ZN/np.sqrt(max(f(DD).sum(),1))
E=S.E-S.E0; Es=np.stack([np.polyval(np.polyfit(tt,E[:,i],3),tt) for i in range(3)],1)
def curve(d,e):
    z=S.pix(n*d-e); return z-np.stack([np.polyval(np.polyfit(tt,z[:,i],1),tt) for i in (0,1)],1)
def best(cv):
    b=(-9,None); z0=mid+np.outer(tt,vel); cv=cv-[np.interp(S.tm,S.T,cv[:,i]) for i in (0,1)]
    for du in np.arange(-.5,.51,.1):
        for dv in np.arange(-.5,.51,.1):
            q=z0+cv+np.outer(tt,(du,dv))
            for x in np.arange(-4,5,1.):
                for y in np.arange(-4,5,1.):
                    s=sn(q+[x,y])
                    if s>b[0]: b=(s,(x,y,du,dv))
    f=lambda p:-sn(z0+cv+np.outer(tt,p[2:])+p[:2]); o=minimize(f,b[1],method='Nelder-Mead',options=dict(initial_simplex=np.array(b[1])+np.vstack([np.zeros(4),np.diag([.4,.4,.05,.05])]),maxiter=200)); return -o.fun
from concurrent.futures import ProcessPoolExecutor
def job(d): return d,best(curve(d,E)),best(curve(d,Es))
if __name__=='__main__':
    ds=[2,3,4,5,6,7,8.5,10,12,14,17,20,30,60,1e4]
    with ProcessPoolExecutor(3) as ex: R=list(ex.map(job,ds))
    print('distance au | S/N full | S/N without the TESS orbit part'); [print(f'{d:8.1f} {a:7.2f} {b:7.2f}') for d,a,b in R]
