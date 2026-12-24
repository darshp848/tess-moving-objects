from orb import *; import re,os,math,glob; from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import map_coordinates,uniform_filter; from scipy.signal import fftconvolve
import warnings; warnings.filterwarnings('ignore')
NZ={'zg':.5,'zr':0.,'zi':-.2}; HALF=145; IM=json.load(open('ssois0.json')); IM=[r for r in IM if r['archive']=='ztf']
def load(r,ra,de,half=HALF,step=1.):
    b='ztf/'+r['image'].replace('_sciimg',''); f=fits.open(b+'_scimrefdiffimg.fits.fz'); h=[q for q in f if q.data is not None and q.data.ndim==2][0]
    p=fits.open(b+'_diffimgpsf.fits')[0].data.astype(float); p/=p.sum(); d=h.data.astype(float); d[~np.isfinite(d)]=np.nan
    med=np.nanmedian(d); sd=1.4826*np.nanmedian(abs(d-med)); bad=~np.isfinite(d)|(abs(d-med)>40*sd)
    if bad.mean()>.5: raise ValueError('blank')
    q2=np.where(bad,0,np.clip(d-med,-5*sd,5*sd))**2; loc=np.sqrt(uniform_filter(q2,15)/np.maximum(uniform_filter((~bad).astype(float),15),.1)); sd=np.maximum(sd,loc)
    s=10**(.4*(h.header['MAGZP']-25-NZ[r['filt']])); w=np.where(bad,0,1/sd**2); d=np.where(bad,0,d-med); k=p[::-1,::-1]
    psi=s*fftconvolve(d*w,k,'same'); phi=s*s*np.clip(fftconvolve(w,k*k,'same'),0,None); m5=25-2.5*math.log10(5/math.sqrt(np.median(phi[~bad])))
    if not 17.5<m5<21.8: raise ValueError('depth %.1f'%m5)
    e=phi<.3*np.median(phi[~bad]); psi[e]=0; phi[e]=0; n=np.arange(-half,half+step/2,step); E,N=np.meshgrid(n,n)
    X,Y=WCS(h.header).world_to_pixel_values(ra+E/3600/math.cos(math.radians(de)),de+N/3600); a,b_=[map_coordinates(q,[Y,X],order=1,cval=0) for q in (psi,phi)]
    t=a/np.sqrt(np.maximum(b_,1e-12)); nm=max(1,1.4826*np.median(abs(t[b_>0]))) if (b_>0).mean()>.2 else np.inf
    if not np.isfinite(nm): raise ValueError('edge')
    return a/nm**2,b_/nm**2,m5
def loadall(lo,hi,x):
    R=[r for r in IM if lo<=r['day']<=hi and os.path.exists('ztf/'+r['image'].replace('_sciimg','')+'_scimrefdiffimg.fits.fz') and os.path.exists('ztf/'+r['image'].replace('_sciimg','')+'_diffimgpsf.fits')]
    ep=[obs(r['mjd']+15/86400,'ztf') for r in R]; S0=sky(x[None],ep)[:,:,0]; ok=[];A=[];B=[]
    for i,r in enumerate(R):
        try: a,b,m=load(r,*S0[i]); A.append(a);B.append(b);ok.append(i); r['m5']=m
        except Exception as e: print('  skip',r['image'][:28],e)
    return [R[i] for i in ok],[ep[i] for i in ok],S0[ok],np.array(A),np.array(B)
if __name__=='__main__':
    lo,hi=float(sys.argv[1]),float(sys.argv[2]); x=np.load('x0.npy'); R,ep,S0,A,B=loadall(lo,hi,x); n=len(R); f=np.load('post0.npy')[:1500]; s=sky(f,ep,4.); cd=np.cos(np.radians(S0[:,1]))[:,None]
    DX=(s[:,0]-S0[:,:1])*cd*3600; DY=(s[:,1]-S0[:,1:])*3600; print(n,'images, total depth',(25-2.5*np.log10(5/np.sqrt(sum(np.median(b) for b in B)))).round(2),'offset range',np.abs(DX).max().round(1),np.abs(DY).max().round(1))
    m=abs(A)/np.sqrt(np.maximum(B,1e-12))>12; A[m]=0;B[m]=0
    g=np.arange(-6,7); I=np.arange(n)
    def best(cx,cy,full=False):
        b=(-9,)
        for u_ in g:
            for v_ in g:
                X=np.rint(DX+cx+u_+HALF).astype(int); Y=np.rint(DY+cy+v_+HALF).astype(int); ok=(X>=0)&(X<=2*HALF)&(Y>=0)&(Y<=2*HALF); X=np.clip(X,0,2*HALF);Y=np.clip(Y,0,2*HALF)
                p=(A[I[:,None],Y,X]*ok).sum(0); q=(B[I[:,None],Y,X]*ok).sum(0); z=p/np.sqrt(np.maximum(q,1e-9)); k=z.argmax()
                if z[k]>b[0]: b=(z[k],u_,v_,k,p[k]/q[k])
        return b
    t=best(0,0); ctl=[]
    for rr,na in ((35,8),(60,16),(90,24)):
        for a in np.arange(na)*2*np.pi/na: ctl.append(best(rr*np.cos(a),rr*np.sin(a))[0])
    ctl=np.array(ctl); print('target S/N %.2f at offset %d %d, r mag %.2f; controls max %.2f median %.2f'%(t[0],t[1],t[2],25-2.5*np.log10(t[4]),ctl.max(),np.median(ctl)))
    k=t[3]; X=np.rint(DX[:,k]+t[1]+HALF).astype(int); Y=np.rint(DY[:,k]+t[2]+HALF).astype(int); a=A[I,Y,X]; b=B[I,Y,X]; day=np.array([r['day'] for r in R]); print('largest weight share %.2f'%(b.max()/b.sum()))
    for h in (day<np.median(day),day>=np.median(day)): print('half S/N %.2f'%(a[h].sum()/np.sqrt(b[h].sum())))
    for i,r in enumerate(R): print('%7.2f %s m5 %.2f S/N %.1f'%(day[i],r['filt'],r['m5'],a[i]/np.sqrt(max(b[i],1e-9))))
    np.savez('zst.npz',A=A,B=B,S0=S0,best=f[k],off=t[1:3],day=day)
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    w=25; P=sum(A[i][np.ix_(np.clip(np.arange(Y[i]-w,Y[i]+w+1),0,2*HALF),np.clip(np.arange(X[i]-w,X[i]+w+1),0,2*HALF))] for i in I); Q=sum(B[i][np.ix_(np.clip(np.arange(Y[i]-w,Y[i]+w+1),0,2*HALF),np.clip(np.arange(X[i]-w,X[i]+w+1),0,2*HALF))] for i in I); plt.imshow(P/np.sqrt(np.maximum(Q,1e-9)),origin='lower',vmin=-3,vmax=8); plt.colorbar(); plt.savefig('zst.png')
