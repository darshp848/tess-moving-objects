"""Rule 6. vst.py prep: reduce the four OmegaCAM frames around the predicted region, tie them to Gaia, write filtered flux and noise maps on
one sky grid in the frame that moves with the object. Prints nothing about the region itself. vst.py inject | control | look."""
import sys,csv,io,glob; from joint import *; from q import maximum_filter,median_filter,gaussian_filter,map_coordinates,Im
import requests; from astropy.io import fits; from astropy.wcs import WCS; from scipy.optimize import least_squares; from scipy.spatial import cKDTree
import warnings; warnings.filterwarnings('ignore')
V=D+'vst/'; FN=['v022402046','v022716336','v023030947','v023345388']; T0S=[Time('2019-06-28T'+x).mjd for x in ('02:24:02.045','02:27:16.336','02:30:30.947','02:33:45.388')]; TM=[t+75/86400 for t in T0S]
P=np.load(D+(sys.argv[2] if len(sys.argv)>2 else 'post.npy')); O,_=orbits(P,[TM[0]]); UU=[O.seen(*observer(t,'309'))[0] for t in TM]; md=np.median(UU[0],1); RA,DE=[float(v) for v in known.unit2sky(md/np.linalg.norm(md))]; cd=np.cos(np.radians(DE)); EN=[np.array(f.offsets(U,RA,DE)) for U in UU]; MOV=np.array([np.median(e-EN[0],1) for e in EN]); C2=np.cov(EN[0])+np.eye(2)*.1**2; iC=np.linalg.inv(C2); mu=EN[0].mean(1)
G_=.3; NX,NY=2*2200+1,2*1400+1; ge=(np.arange(NX)-2200)*G_; gn=(np.arange(NY)-1400)*G_       # offsets E, N from RA, DE at the first image
def matched(a,bad,s):
    w=gaussian_filter((~bad).astype(np.float32),s); G=np.where(w>.6,gaussian_filter(np.where(bad,0,a).astype(np.float32),s),np.nan); K=64; H,W=a.shape; e=G[:H//K*K,:W//K*K].reshape(H//K,K,W//K,K); m=np.nanmedian(e,axis=(1,3),keepdims=True); sd=1.4826*np.nanmedian(np.abs(e-m),axis=(1,3)); sd=median_filter(np.where(np.isfinite(sd),sd,np.nanmedian(sd)),5); yy,xx=np.indices(a.shape,dtype=np.float32); return G,map_coordinates(sd.astype(np.float32),[(yy+.5)/K-.5,(xx+.5)/K-.5],order=1,mode='nearest')
def gaia():
    fn=D+'gaia_vst.csv'
    import os
    if not os.path.exists(fn):
        r=requests.get('https://datalab.noirlab.edu/tap/sync',params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',MAXREC=100000,QUERY=f"SELECT ra,dec,pmra,pmdec,phot_g_mean_mag,bp_rp FROM gaia_dr3.gaia_source WHERE ra BETWEEN {RA-.5} AND {RA+.5} AND dec BETWEEN {DE-.35} AND {DE+.35} AND phot_g_mean_mag BETWEEN 16 AND 20.5 AND pmra IS NOT NULL AND bp_rp IS NOT NULL"),timeout=110); assert not r.text.lstrip().startswith('<'),r.text[-300:]; open(fn,'w').write(r.text)
    g=np.array([[float(v) for v in x.values()] for x in csv.DictReader(open(fn))]); dt=2019.49-2016; x=g[:,5]; return g[:,0]+g[:,2]*dt/3.6e6/cd,g[:,1]+g[:,3]*dt/3.6e6,g[:,4]+.12879-.24662*x+.027464*x**2+.049465*x**3
def frame(k,gr,gd,gm,add=None):
    """Filtered flux (r 25 = 1 count scale) and noise on the moving grid."""
    F=np.full((NY,NX),np.nan,np.float32); S=np.full((NY,NX),np.nan,np.float32); xg=(gr-RA)*cd*3600; yg=(gd-DE)*3600; h=fits.open(V+FN[k]+'.fits.fz'); info=[]
    for x in range(1,33):
        H=h[x].header; W=WCS(H); cx,cy=W.all_world2pix(RA,DE,0); 
        if cx+48<-2300-0 or cx>2144+2300 or cy<-1500*1.0-600 or cy>4200+2100: continue
        d=h[x].data.astype(np.float32); ov=np.median(np.r_['1',d[:4100,4:44],d[:4100,2100:2140]],axis=1); d=d[:4100,48:2096]-median_filter(ov,51)[:,None]; bad=~np.isfinite(d)|(d>50000)|(d<5); K=32; ny,nx=4100//K,2048//K; g=np.nanmedian(np.where(bad,np.nan,d)[:ny*K,:nx*K].reshape(ny,K,nx,K),axis=(1,3)); g=median_filter(np.where(np.isfinite(g),g,np.nanmedian(g)),5); yy,xx=np.indices(d.shape,dtype=np.float32); bg=map_coordinates(g.astype(np.float32),[(yy+.5)/K-.5,(xx+.5)/K-.5],order=1,mode='nearest'); a=(d-bg)/np.clip(bg/np.median(bg),.5,2)
        a[bad]=0; s=Im.star(np.where(bad,np.nan,a),bad)/2.355; G,sd=matched(a,bad,s); sn=np.nan_to_num(G/sd,nan=-99.); p=np.argwhere((sn==maximum_filter(sn,11))&(sn>25)); p=p[(p[:,0]>12)&(p[:,0]<4088)&(p[:,1]>12)&(p[:,1]<2036)]; c=np.array([[xx_+.5*(sn[y_,xx_+1]-sn[y_,xx_-1])/(2*sn[y_,xx_]-sn[y_,xx_+1]-sn[y_,xx_-1]),y_+.5*(sn[y_+1,xx_]-sn[y_-1,xx_])/(2*sn[y_,xx_]-sn[y_+1,xx_]-sn[y_-1,xx_])] for y_,xx_ in p])
        ra,de=W.all_pix2world(c[:,0]+48,c[:,1],0); u=np.c_[(ra-RA)*cd*3600,(de-DE)*3600]; tr=cKDTree(np.c_[xg,yg])
        # first offset: the most common difference within 25"
        o=[]; [o.extend((np.c_[xg,yg][j]-u[i]).tolist()) for i,j in enumerate(tr.query_ball_point(u,25.))]; o=np.array(o)
        if len(o)<20: continue
        t2=cKDTree(o); cnt=[len(q) for q in t2.query_ball_point(o,1.)]; o0=o[int(np.argmax(cnt))]; o0=np.median(o[t2.query_ball_point(o0,1.)],0); A=np.c_[np.ones(len(u)),u/500]; sol=np.vstack([o0,np.zeros((2,2))]); 
        for tol in (1.5,.6,.3):
            v=u+A@sol; dd,j=tr.query(v); m=dd<tol; sol=np.linalg.lstsq(A[m],np.c_[xg,yg][j[m]]-u[m],rcond=None)[0]
        v=u+A@sol; dd,j=tr.query(v); m=dd<.3; ap=1/(4*np.pi*s*s); fl=G[p[m][:,0],p[m][:,1]]/ap; gd_=(gm[j[m]]>17.5)&(gm[j[m]]<20); zp=float(np.median(gm[j[m]][gd_]+2.5*np.log10(fl[gd_])))
        # inverse map: pixel for every grid point (affine fit on the matched stars)
        inv=np.linalg.lstsq(np.c_[np.ones(m.sum()),np.c_[xg,yg][j[m]]/500],c[m],rcond=None)[0]; rms=np.std(np.c_[xg,yg][j[m]]-v[m],0)
        E,N=np.meshgrid(ge+MOV[k,0],gn+MOV[k,1]); X=(inv[0,0]+inv[1,0]*E/500+inv[2,0]*N/500).astype(np.float32); Y=(inv[0,1]+inv[1,1]*E/500+inv[2,1]*N/500).astype(np.float32); inn=(X>4)&(X<2043)&(Y>4)&(Y<4095)
        if add is not None:      # made-up sources: E, N at the first image, r magnitude
            for e_,n_,m_ in zip(*add[k]):
                px,py=inv[0]+inv[1]*e_/500+inv[2]*n_/500
                if 14<px<2033 and 14<py<4085: Y_,X_=int(round(py)),int(round(px)); q=np.s_[Y_-14:Y_+15,X_-14:X_+15]; b_,a_=np.mgrid[q]; a[q]+=10**(.4*(zp-m_))/(2*np.pi*s*s)*np.exp(-((a_-px)**2+(b_-py)**2)/2/s**2)
            G,sd=matched(a,bad,s)
        sc=10**(.4*(25-zp))/ap; Gg=np.nan_to_num(G,nan=-1e6); v1=map_coordinates(Gg,[Y[inn],X[inn]],order=1)*sc; F[inn]=np.where(v1<-1e4*sc*.01,np.nan,v1) if False else np.where(map_coordinates((Gg<-1e5).astype(np.float32),[Y[inn],X[inn]],order=0)>0,np.nan,v1); S[inn]=map_coordinates(sd,[Y[inn],X[inn]],order=1)*sc
        info.append((x,int(m.sum()),rms.round(3).tolist(),round(s*2.355*.2134,2),round(zp,2),round(float(25-2.5*np.log10(5*np.median(sd)*sc)),2),round(float(inn.mean()),2)))
    return F,S,info
def allframes(add=None,log=print):
    g=gaia(); R=[]
    for k in range(4):
        F,S,i=frame(k,*g,add=add); R.append((F,S))
        if log: log('frame',k+1,'(CCD, stars, rms ", FWHM ", zero point, 5-sigma depth, share of the grid)',i,flush=True)
    return np.array([r[0] for r in R]),np.array([r[1] for r in R])
if __name__=='__main__':
    print('place at first image %.6f %.6f'%(RA,DE),'sigma',np.sqrt(np.linalg.eigvalsh(C2)).round(1),'motion of the four images E,N "',MOV.round(3).tolist(),flush=True)
    F,S=allframes(); np.savez(D+'vst_maps.npz',F=F,S=S); w=1/S**2; print('depth of the sum, 5 sigma',round(float(25-2.5*np.log10(5*np.nanmedian(1/np.sqrt(np.nansum(np.where(np.isfinite(F),w,0),0))))),2),'share of the 99% ellipse with 3 or more frames',end=' ')
    E,N=np.meshgrid(ge,gn); d=(iC[0,0]*(E-mu[0])**2+2*iC[0,1]*(E-mu[0])*(N-mu[1])+iC[1,1]*(N-mu[1])**2)<9.21; print(round(float((np.isfinite(F).sum(0)>=3)[d].mean()),3))
