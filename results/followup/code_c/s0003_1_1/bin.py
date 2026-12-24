"""One star against two stars of the image's own width at a place; and the same on real stars of like brightness nearby as control."""
from pk import *
def psf(xx,yy,x,y,w): return (1+((xx-x)**2+(yy-y)**2)/w**2/3)**-3
def two(a,w,bd,ra,de,cal,n=9,sep=None):
    x0,y0=map(float,w.all_world2pix(ra,de,0)); x0+=cal['dx']; y0+=cal['dy']; X,Y=int(round(x0)),int(round(y0)); s=a[Y-n:Y+n+1,X-n:X+n+1].astype(float); yy,xx=np.mgrid[Y-n:Y+n+1,X-n:X+n+1]
    if s.shape!=(2*n+1,2*n+1): return None
    b=a[max(Y-80,0):Y+80,max(X-80,0):X+80]; e=1.48*np.median(abs(b-np.median(b))); m=np.hypot(xx-x0,yy-y0)<n-1; wd=cal['width']
    def lin(pos):
        Z=np.stack([psf(xx,yy,p,q,wd)[m] for p,q in pos]+[np.ones(m.sum())],1); c,*_=np.linalg.lstsq(Z,s[m],rcond=None); return ((s[m]-Z@c)**2).sum()/e**2,c,np.sqrt(np.diag(np.linalg.inv(Z.T@Z)))*e
    from scipy.optimize import minimize
    g=np.arange(-6,7.); C1=min(((lin([(x0+i,y0+j)])[0],i,j) for i in g for j in g)); r1=minimize(lambda p:lin([(x0+p[0],y0+p[1])])[0],C1[1:],method='Nelder-Mead'); 
    best=None
    for i in np.arange(-6,7,2.):
        for j in np.arange(-6,7,2.):
            c=lin([(x0+r1.x[0],y0+r1.x[1]),(x0+i,y0+j)])
            if c[1][1]>0 and (best is None or c[0]<best[0]): best=(c[0],i,j)
    r2=minimize(lambda p:lin([(x0+p[0],y0+p[1]),(x0+p[2],y0+p[3])])[0]+1e3*max(0,np.hypot(*p[:2])-8)+1e3*max(0,np.hypot(*p[2:])-8),[*r1.x,best[1],best[2]],method='Nelder-Mead',options=dict(maxiter=3000,xatol=.01,fatol=.01)); c=lin([(x0+r2.x[0],y0+r2.x[1]),(x0+r2.x[2],y0+r2.x[3])]); o=[]
    for k in (0,1):
        r,d=map(float,w.all_pix2world(x0+r2.x[2*k]-cal['dx'],y0+r2.x[2*k+1]-cal['dy'],0)); o.append(dict(ra=r,dec=d,flux=c[1][k],sn=c[1][k]/c[2][k]))
    o.sort(key=lambda q:-q['dec']); f1=lin([(x0+r1.x[0],y0+r1.x[1])]); r,d=map(float,w.all_pix2world(x0+r1.x[0]-cal['dx'],y0+r1.x[1]-cal['dy'],0)); ce=[sum(q[k]*max(q['flux'],0) for q in o)/sum(max(q['flux'],1e-9) for q in o) for k in('ra','dec')]
    return dict(chi1=r1.fun,chi2=c[0],npix=int(m.sum()),one=(r,d,f1[1][0]/f1[2][0]),two=o,centre=ce)
def show(im,ra,de,band=None,ctrl=25):
    l=[x for x in lst2(ra,de) if x['image']==im][0]; G,w,a,bd,sd=smap(l,True); cr,cd=map(float,w.all_pix2world(a.shape[1]/2,a.shape[0]/2,0)); cal=calib(G,w,a,l['band'],cr,cd); q=two(a,w,bd,ra,de,cal); c=np.cos(np.radians(de)); A_,B_=q['two']
    zp=cal['ns']*1.; print(im,l['band'],'one star chi2 %.0f, two stars %.0f, %d pixels: gain %.0f; north S/N %.1f, south S/N %.1f, flux ratio S/N %.2f; south minus north E %.2f N %.2f; centre %.6f %.6f'%(q['chi1'],q['chi2'],q['npix'],q['chi1']-q['chi2'],A_['sn'],B_['sn'],B_['flux']/A_['flux'],(B_['ra']-A_['ra'])*c*3600,(B_['dec']-A_['dec'])*3600,*q['centre']))
    K_=cat(cr,cd); f=22.5-2.5*np.log10(np.maximum(K_['flux_'+l['band']],1e-3)); T=K_[(K_['type']=='PSF')&(abs(f-22.3)<.35)]; g=[]
    for s in T:
        x,y=w.all_world2pix(s['ra'],s['dec'],0)
        if not(40<x<a.shape[1]-40 and 40<y<a.shape[0]-40) or bd[int(y),int(x)]: continue
        d=np.hypot((K_['ra']-s['ra'])*c,K_['dec']-s['dec'])*3600
        if ((d>.1)&(d<4)&(K_['flux_r']>.4)).any(): continue
        z=two(a,w,bd,s['ra'],s['dec'],cal); 
        if z: g.append(z['chi1']-z['chi2'])
        if len(g)>=ctrl: break
    print('    the same gain for %d catalog stars of mag 22.0 to 22.6: median %.0f, largest %.0f'%(len(g),np.median(g) if g else -1,max(g) if g else -1),flush=True); return l,q,cal
if __name__=='__main__':
    for im,ra,de in (('c4d_180907_054921',14.48165,-16.65765),('c4d_180907_055029',14.48164,-16.65766),('c4d_180911_034246',14.41594,-16.70554),('c4d_180911_034044',14.41596,-16.70553)): show(im,ra,de)
