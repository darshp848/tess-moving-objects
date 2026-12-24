import numpy as np, warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import gaussian_filter; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, csv
from scipy.optimize import least_squares
D='/root/work/fu13/cfht/'; I={'2089318':(215.69128,-25.41169),'2089319':(215.69123,-25.41169),'2089320':(215.69119,-25.41168),'2089323':(215.69067,-25.41158)}
g=np.array([(float(x['ra'])+float(x['pmra'] or 0)*1.25/3.6e6/.903,float(x['dec'])+float(x['pmdec'] or 0)*1.25/3.6e6,float(x['phot_g_mean_mag'] or 99)) for x in csv.DictReader(open(D+'gaia.csv'))])
def gf(a,x,y,n=6,s0=1.8):
    if a[int(round(y))-3:int(round(y))+4,int(round(x))-3:int(round(x))+4].size<49: return 0,0,0,0,0
    yy0,xx0=int(round(y)),int(round(x)); sub=a[yy0-8:yy0+9,xx0-8:xx0+9]; k=np.unravel_index(np.argmax(gaussian_filter(sub,1)),sub.shape) if n==6 and s0==1.8 else (8,8); x,y=xx0-8+k[1],yy0-8+k[0]
    xi,yi=int(round(x)),int(round(y)); b=a[yi-n:yi+n+1,xi-n:xi+n+1].astype(float); yy,xx=np.indices(b.shape)-n; f=lambda p:(p[0]*np.exp(-((xx-p[1])**2+(yy-p[2])**2)/2/p[3]**2)+p[4]-b).ravel(); r=least_squares(f,[b.max()-np.median(b),x-xi,y-yi,s0,np.median(b)]); no=1.48*np.median(abs(a-np.median(a))); C=np.linalg.inv(r.jac.T@r.jac)*no**2; return xi+r.x[1],yi+r.x[2],abs(r.x[3]),r.x[0]/np.sqrt(C[0,0]),np.sqrt(C[1,1])
def gt(a,x,y,sg,n=7):
    b=a[y-n:y+n+1,x-n:x+n+1]; yy,xx=np.indices(b.shape)-n; no=1.48*np.median(abs(a-np.median(a))); f=lambda p:((p[0]*np.exp(-((xx-p[1])**2+(yy-p[2])**2)/2/sg**2)+p[3]+p[4]*xx+p[5]*yy-b)/no).ravel(); r=least_squares(f,[b.max()-np.median(b),0,0,np.median(b),0,0]); C=np.linalg.pinv(r.jac.T@r.jac); return x+r.x[1],y+r.x[2],sg,r.x[0]/np.sqrt(C[0,0]),np.sqrt(C[1,1])
F,ax=plt.subplots(1,4,figsize=(9,2.6))
for q,(i,(r0,d0)) in zip(ax,I.items()):
    h=[x for x in fits.open(D+i+'.fits') if x.header.get('EXTNAME')=='ccd00'][0]; a=h.data.astype(float); w=WCS(h.header); cd=.9033; L=[]
    for r,d,m in g[(g[:,2]>16.5)&(g[:,2]<20)]:
        x,y=map(float,w.all_world2pix(r,d,0))
        if 15<x<a.shape[1]-15 and 15<y<a.shape[0]-15:
            try: X=gf(a,x,y)
            except Exception as ee: print(type(ee),ee) if len(L)<0 else None; continue
            if X[3]>8 and .8<X[2]<6 and np.hypot(X[0]-x,X[1]-y)<12: L.append((X[0],X[1],(r-r0)*cd*3600,(d-d0)*3600,X[2]))
    print(i,'stars fitted',len(L)); L=np.array(L); ok=np.ones(len(L),bool)
    for _ in range(5): B=np.c_[np.ones(len(L)),L[:,0]-600,L[:,1]-600]; M=np.linalg.lstsq(B[ok],L[ok,2:4],rcond=None)[0]; e=np.hypot(*(B@M-L[:,2:4]).T); ok=e<max(.15,2.5*np.median(e[ok]))
    # start: 9.1 W 2.4 N of the place
    T=M[1:].T; c=np.linalg.solve(T,np.array([-9.1,2.4])-M[0])+600
    # the bright star next to it: centre from a fit, then subtract the image turned by 180 degrees about that centre
    from scipy.ndimage import map_coordinates
    sg=np.median(L[ok,4]); T=M[1:].T; st=((215.68735562-r0)*cd*3600,(-25.41076982-d0)*3600); c=np.linalg.solve(T,np.array(st)-M[0])+600; X=gf(a,c[0],c[1]); med=np.median(a); yy,xx=np.mgrid[int(X[1])-45:int(X[1])+46,int(X[0])-45:int(X[0])+46]; cut=a[yy,xx]-med; best=None
    for dx in np.arange(-.6,.61,.1):
        for dy in np.arange(-.6,.61,.1):
            r=map_coordinates(a,[2*(X[1]+dy)-yy,2*(X[0]+dx)-xx],order=3)-med; rr=np.hypot(xx-X[0],yy-X[1]); q0=np.sum(((cut-r)**2)[rr<14])
            if best is None or q0<best[0]: best=(q0,dx,dy,r)
    D2=cut-best[3]; s=gaussian_filter(D2,sg); no=1.48*np.median(abs(s-np.median(s))); rr=np.hypot(xx-X[0],yy-X[1]); E=lambda x,y: np.array([1,x-600,y-600])@M; pr=np.linalg.solve(T,-M[0])+600; near=(np.hypot(xx-pr[0],yy-pr[1])*.186<20)&(rr>17); k=np.argmax(np.where(near,s,-1e9)); py,px=np.unravel_index(k,s.shape)
    Z=gt(D2,int(px),int(py),sg); e=E(xx[0,0]+Z[0],yy[0,0]+Z[1]); print(i,'stars',ok.sum(),'star sigma %.2f px; after subtraction: peak S/N %.1f; fit E %.2f N %.2f +- %.2f arcsec S/N %.1f'%(sg,s[py,px]/no,*e,Z[4]*.186,Z[3]),'RA %.6f Dec %.6f'%(r0+e[0]/3600/cd,d0+e[1]/3600),'distance from the star %.1f arcsec'%(np.hypot(xx[0,0]+Z[0]-X[0],yy[0,0]+Z[1]-X[1])*.186))
    q.imshow(np.hstack([gaussian_filter(cut,1),gaussian_filter(D2,1)]),vmin=-3*no*1.5,vmax=8*no*1.5,cmap='gray',origin='lower'); q.plot(Z[0],Z[1],'o',mfc='none',mec='r',ms=12); q.plot(Z[0]+91,Z[1],'o',mfc='none',mec='r',ms=12); q.set_title(i,fontsize=7); q.set_xticks([]); q.set_yticks([])
F.tight_layout(); F.savefig('/root/work/fu13/cf4.png',dpi=90)
