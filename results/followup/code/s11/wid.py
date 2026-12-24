from env import *
from scipy.ndimage import map_coordinates
from scipy.optimize import least_squares
def go(d,orb,D_,hit,y0,y1,x0,x1,sector=11,sel=None):
    m=json.load(open(d/'meta.json')); idx=np.array([b['bin'] for b in m['bins']]); t=np.array([b['btjd'] for b in m['bins']]); nz=np.array([b['noise'] for b in m['bins']]); bg=np.array([b['bg'] for b in m['bins']]); cube=np.load(d/'cube.npy',mmap_mode='r')
    F=type('F',(),{})(); F.meta=m; F.t=t; F.w=load.get_wcs(m); F.obs=geom.observer(t); F.tref=1610.3392999820285
    S=pickle.load(open(SC/orb,'rb'))[1]; M=orbit.Model(F,hit['x'],hit['y']); P=M.path(S['chain'][S['chain_z'].argmax()][None])[0]
    A=np.array(cube[:,y0:y1,x0:x1],'f4')[idx]; R=np.full(A.shape,np.nan,'f4')
    for i in range(len(t)):
        k=np.where((np.abs(t-t[i])>.3)&(np.abs(t-t[i])<1.5))[0]
        if len(k)>=20: R[i]=A[i]-np.median(A[k],0)
    sg=1.48*np.nanmedian(np.abs(R[bg<20]),0); v=np.polyfit(t-F.tref,P,1)[0]; u=v/np.hypot(*v); q=np.arange(-6,6.01,.5); GX,GY=np.meshgrid(q,q); out=[]
    grp=np.arange(len(t))//24; boot=[]
    IN=[];IW=[]
    for g in np.unique(grp):
        n=w=np.zeros(GX.shape)
        for i in np.where((grp==g)&(bg<100)&np.isfinite(R[:,5,5]))[0]:
            X=P[i,0]-x0+GX*u[0]-GY*u[1]; Y=P[i,1]-y0+GX*u[1]+GY*u[0]; s=1/max(nz[i],np.median(nz))**2; n=n+s*map_coordinates(np.clip(R[i],-5*sg,5*sg)/sg**2,[Y,X],order=1); w=w+s*map_coordinates(1/sg**2,[Y,X],order=1)
        IN.append(n);IW.append(w)
    IN,IW=np.array(IN),np.array(IW)
    def fit(k):
        I=IN[k].sum(0)/np.maximum(IW[k].sum(0),1e-9); f=lambda p:(p[0]*np.exp(-(GX-p[1])**2/2/p[3]**2-(GY-p[2])**2/2/p[4]**2)+p[5]-I)[(np.abs(GX)<4)&(np.abs(GY)<4)]; r=least_squares(f,[I.max(),0,0,1,1,0],bounds=([0,-2,-2,.4,.4,-9],[99,2,2,4,4,9])); return np.r_[r.x[0]*2*np.pi*r.x[3]*r.x[4],r.x[1:3],r.x[3:5]*2.355]
    a=fit(np.arange(len(IN))); rng=np.random.default_rng(0); b=np.array([fit(rng.integers(len(IN),size=len(IN))) for _ in range(60)]); return a,b.std(0)
for n,a in (('peak',(Path('/dev/shm/s11/raw'),'orbit_g3.pkl',D,HIT,1780,1875,760,1190)),('2013 AZ60',(Path('/dev/shm/s11/azraw'),'orbit_az.pkl',None,json.load(open(SC/'hit_az.json')),1395,1475,870,1200))):
    v,e=go(*a); print(n,'flux',v[0].round(2),'+-',e[0].round(2),'offset along, across',v[1:3].round(2),'FWHM px along',v[3].round(2),'+-',e[3].round(2),'across',v[4].round(2),'+-',e[4].round(2),flush=True)
