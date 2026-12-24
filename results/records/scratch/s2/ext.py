from zstack import *; from scipy.ndimage import gaussian_filter
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
def raw(r,ra,de,half=130,step=1.):
    b='ztf/'+r['image'].replace('_sciimg',''); f=fits.open(b+'_scimrefdiffimg.fits.fz'); h=[q for q in f if q.data is not None and q.data.ndim==2][0]
    d=h.data.astype(float); med=np.nanmedian(d); sd=1.4826*np.nanmedian(abs(d-med)); bad=~np.isfinite(d)|(abs(d-med)>5*sd)|(d==0); bad=uniform_filter(bad.astype(float),3)>0; d=np.where(bad,0,d-med); w=(~bad)/sd**2
    s=10**(.4*(h.header['MAGZP']-25-NZ[r['filt']])); n=np.arange(-half,half+step/2,step); E,N=np.meshgrid(n,n); W_=WCS(h.header); X,Y=W_.world_to_pixel_values(ra+E/3600/math.cos(math.radians(de)),de+N/3600)
    d=d/s; w=w*s**2; a=map_coordinates(d*w,[Y,X],order=1,cval=0); c=map_coordinates(w,[Y,X],order=1,cval=0); return a,c      # flux per ztf px (1.012")
if __name__=='__main__':
    x=np.load(sys.argv[1]); lo,hi=float(sys.argv[2]),float(sys.argv[3]); R=[r for r in IM if lo<=r['day']<=hi and os.path.exists('ztf/'+r['image'].replace('_sciimg','')+'_scimrefdiffimg.fits.fz')]
    ep=[obs(r['mjd']+15/86400,'ztf') for r in R]; S0=sky(x[None],ep)[:,:,0]; P=0;Q=0;par=[]
    for i,r in enumerate(R):
        try: a,c=raw(r,*S0[i])
        except Exception as e: continue
        if (c>0).mean()<.5: continue
        a,c=np.nan_to_num(a),np.nan_to_num(c)
        P=P+a;Q=Q+c;par.append((r['filt'],a,c))
    np.savez('ext.npz',P=P,Q=Q); D=P/np.maximum(Q,1e-12); print(len(par))
    fig,ax=plt.subplots(1,4,figsize=(22,6)); e=130
    for A_,(t,p,q) in zip(ax,[('all',P,Q),('r',sum(a for f,a,c in par if f=='zr'),sum(c for f,a,c in par if f=='zr')),('g',sum(a for f,a,c in par if f=='zg'),sum(c for f,a,c in par if f=='zg'))]):
        g=gaussian_filter(p,3)/np.maximum(gaussian_filter(q,3),1e-12); g=np.nan_to_num(g); sd=1.48*np.median(abs(g-np.median(g)))+1e-9; im=A_.imshow(g/sd,origin='lower',extent=(-e,e,-e,e),vmin=-3,vmax=8); A_.set_title(t+' (S/N, sigma 3")'); plt.colorbar(im,ax=A_)
    yy,xx=np.mgrid[-130:131,-130:131]
    def ap(cx,cy,rad): m=np.hypot(xx-cx,yy-cy)<rad; return P[m].sum()/max(Q[m].sum(),1e-12)*np.pi*rad**2/1.012**2
    for rad in (2,3,5,8,12,16,20,25,30):
        c=np.array([ap(70*np.cos(t)+0,70*np.sin(t),rad) for t in np.linspace(0,2*np.pi,24,endpoint=False)]+[ap(100*np.cos(t)+0,100*np.sin(t),rad) for t in np.linspace(0,2*np.pi,24,endpoint=False)]); f=ap(0,0,rad)-np.median(c); sd=1.48*np.median(abs(c-np.median(c))); print(rad,'flux %.2f S/N %.1f'%(f,f/sd),'r mag %.2f'%(25-2.5*np.log10(max(f,1e-3))))
    plt.savefig('ext.png',dpi=50)
