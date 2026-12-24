exec(open('cfl.py').read().split("try:\n")[0])
from scipy.optimize import least_squares
K=np.genfromtxt('ls_cf.csv',delimiter=',',skip_header=1,usecols=(0,1,2)); T=np.genfromtxt('ls_cf.csv',delimiter=',',skip_header=1,usecols=(3,),dtype=str); st_=K[(T=='PSF')&(K[:,2]>17.5)&(K[:,2]<21.5)]
out=[]
def psf(p,X,Y): r2=((X-p[1])**2+(Y-p[2])**2)/p[3]**2; return p[0]*(1+r2/3)**-3+p[4]
for k in (2429596,2429597,2429598,2429599):
    h=fits.open(f'cf/{k}p.fits'); m=h[-1].header['MJD-OBS']+30/86400; p=np.median(sky(f,[obs(m,'cfht')],4.)[0],1)
    for x in h[1:]:
        a=x.data.astype(float); a[a<=0]=np.nan; a-=np.nanmedian(a); w=WCS(x.header); X0,Y0=map(float,w.all_world2pix(*P0,0))
        if not(40<X0<a.shape[1]-40 and 40<Y0<a.shape[0]-40): continue
        R_=[]
        for s in st_:
            q=w.all_world2pix(s[0],s[1],0); X1,Y1=float(q[0]),float(q[1])
            if not(15<X1<a.shape[1]-15 and 15<Y1<a.shape[0]-15) or np.hypot(X1-X0,Y1-Y0)>1400: continue
            i,j=int(X1),int(Y1); z=a[j-10:j+11,i-10:i+11]; yy,xx=np.mgrid[j-10:j+11,i-10:i+11]
            if not np.isfinite(z).all(): continue
            g=gaussian_filter(z,1.5); y_,x_=np.unravel_index(g.argmax(),g.shape); r=least_squares(lambda q:(psf(q,xx,yy)-z).ravel(),[z.max(),i-10+x_,j-10+y_,2.5,0],loss='soft_l1',f_scale=20); q=r.x
            if 1.2<q[3]<5 and np.hypot(q[1]-X1,q[2]-Y1)<12: R_.append((q[1]-X1,q[2]-Y1,q[3],q[0]*q[3]**2*np.pi*1.5,s[2]))
        R_=np.array(R_); med=np.median(R_[:,:2],0); ok=np.hypot(*(R_[:,:2]-med).T)<1.5; med=np.median(R_[ok,:2],0); wd=np.median(R_[ok,2]); zp=np.median(R_[ok,4]+2.5*np.log10(R_[ok,3])); print(k,x.name,'stars',ok.sum(),'shift px',med.round(2),'scatter',np.std(R_[ok,:2],0).round(2),'width px',wd.round(2),'zp %.2f'%zp)
        n2=np.arange(-14,14.01,.185); E2,N2=np.meshgrid(n2,n2); XX_,YY_=w.all_world2pix(p[0]+E2/3600/c,p[1]+N2/3600,0); im=map_coordinates(np.nan_to_num(a),[YY_+med[1],XX_+med[0]],order=1); nb=1.48*np.nanmedian(abs(a)); out.append((k,im,zp,wd,nb,p))
        q=(p-np.array([14.79742+1.09/3600/c,-5.38391+2.71/3600]))*3600; print('   Legacy source relative to the prediction E %.2f N %.2f'%(-q[0]*c,-q[1]))
import pickle; pickle.dump((out,n2),open('cfl2.pkl','wb'))
S=np.array([o[1]*10**(-.4*(o[2]-30)) for o in out]); M=np.median(S,0); W1=np.array([1/(o[4]*10**(-.4*(o[2]-30)))**2 for o in out])
g=lambda i,s:gaussian_filter(i,s/.185)
fig,ax=plt.subplots(2,3,figsize=(18,12)); ax=ax.ravel()
for a,(i,t) in zip(ax,[(s,str(o[0])) for s,o in zip(S,out)]+[(M,'median, moving frame')]): v=g(i,.3); s=1.48*np.median(abs(v-np.median(v))); a.imshow(v-np.median(v),origin='lower',extent=(-14,14,-14,14),vmin=-3*s,vmax=12*s,cmap='gray_r'); a.set_title(t); a.plot(0,0,'b+')
v=g(M,1.); s=1.48*np.median(abs(v-np.median(v))); ax[5].imshow(v-np.median(v),origin='lower',extent=(-14,14,-14,14),vmin=-3*s,vmax=12*s,cmap='gray_r'); ax[5].set_title('median, sigma 1"'); plt.tight_layout(); plt.savefig('cfl2.png',dpi=55)
rr=np.hypot(E2-.5,N2-1.5); sk=np.median(M[(rr>8)&(rr<13)]); sig=1.48*np.median(abs(M-np.median(M)))
for cx,cy in ((0,0),(.5,1.5),(1.1,2.7)):
    q=np.hypot(E2-cx,N2-cy); print('centre',cx,cy,[(R_,'%.2f'%(30-2.5*np.log10(max((M[q<R_]-sk).sum(),1e-3)))) for R_ in (1,1.5,2,3,4,5)])
