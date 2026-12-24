"""A19 (TMOA19): measure every claimed DECam exposure again. Rules: mpc/RULES.md. Star shape = elliptical Moffat, one shape per chip.
Gaia DR3 tie, planted copies for errors, width, axis ratio, mask codes, edge, other nights, neighbours, Pan-STARRS DR2 magnitude."""
import os; os.environ.setdefault('OMP_NUM_THREADS','1')
import numpy as np,json,sys,glob,time,warnings; warnings.filterwarnings('ignore')
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time,TimeDelta
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
import sep
B='/tmp/claude-0/-home-user-tess-moving-objects/eb3d66f4-f3df-5eb1-803c-7004fc967ec0/scratchpad/'; W=B+'first/A19/'
# image, chip, rounded place from the old notes, place key, mjd night
L=[('c4d_180312_060258','729408-S13','g',155.1044,-13.6871,'M'),('c4d_180312_060456','729409-S13','r',155.1044,-13.6871,'M'),
('c4d_180312_062645','729420-S1','g',155.1037,-13.6870,'M'),('c4d_180312_062843','729421-S1','r',155.1037,-13.6870,'M'),
('c4d_190126_080828','815947-S18','z',154.6395,-16.4872,'J26'),('c4d_190128_035636','816646-N2','r',154.5620,-16.4943,'J28'),
('c4d_190129_024956','817040-N27','r',154.5210,-16.4974,'J29'),('c4d_190129_025055','817041-S25','r',154.5210,-16.4974,'J29'),
('c4d_190216_023302','823875-S15','i',153.7053,-16.4908,'F'),('c4d_200201_083517','928666-N15','g',151.7248,-19.2609,'Y')]
from A19_get import OTH
BAD=(1,3,4,5,8); NAMES={1:'bad',3:'saturated',4:'bleed',5:'cosmic ray',6:'low weight',7:'seen in one of several',8:'streak'}
def moff(dx,dy,q,beta):
    a,b,c=q; return (beta-1)*np.sqrt(max(a*b-c*c,1e-12))/np.pi*(1+a*dx*dx+b*dy*dy+2*c*dx*dy)**-beta
def shape(q,beta):
    ev=np.linalg.eigvalsh([[q[0],q[2]],[q[2],q[1]]]); f=2*np.sqrt(2**(1/beta)-1); return f*np.linalg.det([[q[0],q[2]],[q[2],q[1]]])**-.25, float(np.sqrt(ev[1]/ev[0]))
def stamp(a,x,y,h):
    ix,iy=int(round(x)),int(round(y))
    if ix<h or iy<h or ix>=a.shape[1]-h or iy>=a.shape[0]-h: return None
    yy,xx=np.mgrid[iy-h:iy+h+1,ix-h:ix+h+1]; return a[iy-h:iy+h+1,ix-h:ix+h+1].astype('f8'),xx,yy
class Im:
    def __init__(s,path):
        f=fits.open(path); s.h={**dict(f[0].header),**dict(f[-1].header)}; s.a=np.array(f[-1].data,'f8'); s.w=WCS(f[-1].header); s.dq=np.array(fits.open(path.replace('.image.','.dq.'))[-1].data)
        s.gain=float(s.h.get('GAINA') or 3.6); s.scale=np.sqrt(abs(np.linalg.det(s.w.pixel_scale_matrix)))*3600
        v=s.a[(s.dq==0)&np.isfinite(s.a)]; m=np.median(v); s.rms=1.4826*np.median(abs(v-m)); s.a[~np.isfinite(s.a)]=0
        t=Time(s.h['DATE-OBS'],scale='utc')+TimeDelta(s.h['EXPTIME']/2,format='sec'); t.precision=3; s.t=t; s.yr=t.jyear
        s.air=float(s.h.get('AIRMASS') or np.nan)
    def fit(s,x,y,h=8,mode='pos',q=None,beta=None,a=None,fscale=1.5):
        """mode pos: flux,x,y,bg ; width: + size ; free: + full shape (beta fixed) ; psf: + shape + beta"""
        st=stamp(s.a if a is None else a,x,y,h)
        if st is None: return None
        d,xx,yy=st; q=np.array(s.q if q is None else q); beta=s.beta if beta is None else beta
        bg0=np.median(np.r_[d[0],d[-1],d[:,0],d[:,-1]]); sig=np.sqrt(s.rms**2+np.clip(d-bg0,0,None)/s.gain)
        f0=max((d[h-2:h+3,h-2:h+3]-bg0).sum()*1.4,s.rms*5); u=s.rms*5
        def mod(p):
            qq,bb=q,beta
            if mode=='width': qq=q*np.exp(-2*p[4])
            if mode in('free','psf'):
                la,lb,r=p[4:7]; c=np.tanh(r)*np.exp((la+lb)/2); qq=(np.exp(la),np.exp(lb),c)
            if mode=='psf': bb=1+np.exp(p[7])
            return p[0]*u*moff(xx-x-p[1],yy-y-p[2],qq,bb)+p[3]*s.rms+bg0
        p0=[f0/u,0,0,0]
        if mode=='width': p0+=[0.]
        if mode in('free','psf'): p0+=[np.log(q[0]),np.log(q[1]),np.arctanh(q[2]/np.sqrt(q[0]*q[1]))]
        if mode=='psf': p0+=[np.log(beta-1)]
        try: r=least_squares(lambda p:((mod(p)-d)/sig).ravel(),p0,method='lm',max_nfev=300)
        except Exception: return None
        p=r.x; o=dict(f=p[0]*u,x=x+p[1],y=y+p[2],bg=p[3]*s.rms+bg0,chi2=2*r.cost/(d.size-len(p)))
        if mode=='width': o['s']=float(np.exp(p[4]))
        if mode in('free','psf'):
            o['q']=np.array([np.exp(p[4]),np.exp(p[5]),np.tanh(p[6])*np.exp((p[4]+p[5])/2)]); o['beta']=1+np.exp(p[7]) if mode=='psf' else beta; o['fwhm'],o['ax']=shape(o['q'],o['beta'])
        o['resid']=((d-mod(p))/np.sqrt(s.rms**2+np.clip(mod(p)-o['bg'],0,None)/s.gain)); return o
    def forced(s,x,y,h=8,a=None):
        st=stamp(s.a if a is None else a,x,y,h)
        if st is None: return np.nan
        d,xx,yy=st; A=np.c_[moff(xx-x,yy-y,s.q,s.beta).ravel(),np.ones(d.size)]; return np.linalg.lstsq(A,d.ravel(),rcond=None)[0][0]
    def dqnear(s,x,y,r):
        st=stamp(s.dq,x,y,int(np.ceil(r))+1)
        if st is None: return None
        d,xx,yy=st; return d[np.hypot(xx-x,yy-y)<=r].astype(int)
    def psf(s,x,y):
        """one star shape from Gaia stars, nearest preferred"""
        s.q=np.array([.18,.18,0.]); s.beta=3.
        G=s.gx; sn=[]
        for i in np.argsort(np.hypot(G['x']-x,G['y']-y)):
            if not (16.3<G['g'][i]<19.3) or G['iso'][i]<20: continue
            v=s.dqnear(G['x'][i],G['y'][i],6)
            if v is None or np.any(np.isin(v,BAD)): continue
            o=s.fit(G['x'][i],G['y'][i],h=10,mode='psf')
            if o and o['f']>150*s.rms and np.hypot(o['x']-G['x'][i],o['y']-G['y'][i])<5 and 1.5<o['beta']<15: sn.append(np.r_[np.log(o['q'][:2]),o['q'][2]/np.sqrt(o['q'][0]*o['q'][1]),np.log(o['beta']-1),o['fwhm'],o['ax']])
            if len(sn)>=40: break
        sn=np.array(sn); s.beta=1+np.exp(np.median(sn[:,3])); P=[]
        for i in np.argsort(np.hypot(G['x']-x,G['y']-y)):
            if not (16.3<G['g'][i]<19.3) or G['iso'][i]<20: continue
            v=s.dqnear(G['x'][i],G['y'][i],6)
            if v is None or np.any(np.isin(v,BAD)): continue
            o=s.fit(G['x'][i],G['y'][i],h=10,mode='free')
            if o and o['f']>150*s.rms: P.append(np.r_[np.log(o['q'][:2]),o['q'][2]/np.sqrt(o['q'][0]*o['q'][1]),o['fwhm'],o['ax']])
            if len(P)>=30: break
        P=np.array(P); m=np.median(P,0); s.q=np.array([np.exp(m[0]),np.exp(m[1]),m[2]*np.exp((m[0]+m[1])/2)]); s.fwhm,s.ax=shape(s.q,s.beta); s.npsf=len(P)
    def gaia(s,fn):
        import pandas as pd
        g=pd.read_csv(fn); g=g[np.isfinite(g.pmra)]; dt=s.yr-2016.0; c=np.cos(np.radians(g.dec)); ra=(g.ra+g.pmra*dt/3.6e6/c).values; de=(g.dec+g.pmdec*dt/3.6e6).values
        x,y=s.w.all_world2pix(ra,de,0,quiet=True); T=cKDTree(np.c_[x,y]); iso=T.query(np.c_[x,y],k=2)[0][:,1]
        k=(x>12)&(x<s.a.shape[1]-13)&(y>12)&(y<s.a.shape[0]-13)
        s.gx=dict(x=x[k],y=y[k],g=g.phot_g_mean_mag.values[k],col=g.bp_rp.values[k],iso=iso[k],ruwe=g.ruwe.values[k],ra=ra[k],de=de[k],err=np.hypot(np.hypot(g.ra_error,g.dec_error)/np.sqrt(2),np.nan_to_num(0.0*g.pmra)).values[k])
    def tie(s,tx,ty):
        G=s.gx; r=[]
        for i in range(len(G['x'])):
            if not (16.3<G['g'][i]<20.3) or G['iso'][i]<16 or not G['ruwe'][i]<1.4: continue
            v=s.dqnear(G['x'][i],G['y'][i],4)
            if v is None or np.any(np.isin(v,BAD)): continue
            o=s.fit(G['x'][i],G['y'][i])
            if o is None or o['f']<60*s.rms: continue
            r.append([G['x'][i],G['y'][i],o['x']-G['x'][i],o['y']-G['y'][i],G['col'][i],G['g'][i]])
        r=np.array(r); med=np.median(r[:,2:4],0); r=r[np.hypot(*(r[:,2:4]-med).T)<2.5]; s.tr=r
        def solve(n,R,ref):
            u=(R[:,0]-ref[0])/1000; v=(R[:,1]-ref[1])/1000; A=np.c_[np.ones(len(R)),u,v,u*u,u*v,v*v][:,:n]; ok=np.ones(len(R),bool)
            for _ in range(8):
                C=np.linalg.lstsq(A[ok],R[ok,2:4],rcond=None)[0]; e=R[:,2:4]-A@C; sg=np.maximum(1.4826*np.median(abs(e[ok]),0),.01); ok=np.all(abs(e)<3.5*sg,1)
            sc=np.sqrt((e[ok]**2).sum(0)/(ok.sum()-n)); lev=np.linalg.inv(A[ok].T@A[ok])[0,0]; return C[0],sc*s.scale,int(ok.sum()),sc*np.sqrt(lev)*s.scale,ok,e
        s.solve=solve; M={}
        for nm,n,R in (('linear',3,r),('quadratic',6,r),('shift_near',1,r[np.argsort(np.hypot(r[:,0]-tx,r[:,1]-ty))[:20]])):
            c0,sc,nn,er,ok,e=solve(n,R,(tx,ty)); M[nm]=dict(shift_px=c0.tolist(),scatter_arcsec=sc.tolist(),n=nn,err_arcsec=er.tolist())
            if nm=='linear': s.c0=c0; s.tieerr=er; s.nst=nn; s.sc=sc; s.te=(r[ok],e[ok])
        return M
    def sky(s,x,y): 
        ra,de=s.w.all_pix2world(x-s.c0[0],y-s.c0[1],0); return float(ra),float(de)
    def blanks(s,x,y,n=300,R=900):
        """places with no detected source within 9 px and no bad mask"""
        if not hasattr(s,'tree'):
            d=np.ascontiguousarray(s.a-np.median(s.a)); o=sep.extract(d,1.5,err=s.rms,minarea=5,mask=np.isin(s.dq,(1,)),filter_kernel=np.outer(*[np.exp(-np.arange(-3,4)**2/6.)]*2)) if False else None
            sep.set_extract_pixstack(4000000)
            o=sep.extract(d,2.0,err=s.rms,minarea=6); s.tree=cKDTree(np.c_[o['x'],o['y']]); s.big=o['a']*4
        rng=np.random.default_rng(7); P=[]
        for _ in range(20000):
            px,py=x+rng.uniform(-R,R),y+rng.uniform(-R,R)
            if not(12<px<s.a.shape[1]-13 and 12<py<s.a.shape[0]-13) or np.hypot(px-x,py-y)<25: continue
            if s.tree.query([px,py])[0]<11: continue
            v=s.dqnear(px,py,6)
            if v is None or np.any(v!=0): continue
            P.append((px,py))
            if len(P)>=n: break
        return np.array(P)
def shift_east_north(s,x,y,dx,dy):
    r0,d0=s.w.all_pix2world(x,y,0); r1,d1=s.w.all_pix2world(x+1,y,0); r2,d2=s.w.all_pix2world(x,y+1,0); c=np.cos(np.radians(d0))*3600
    J=np.array([[(r1-r0)*c,(r2-r0)*c],[(d1-d0)*3600,(d2-d0)*3600]],float); return J
def psmag(s,fn,b,fobj):
    import pandas as pd
    p=pd.read_csv(fn); p=p.replace(-999.,np.nan); g=p.gMeanPSFMag-p.rMeanPSFMag; m=p[b+'MeanPSFMag']; dk=p.rMeanPSFMag-p.rMeanKronMag; dk=dk-np.nanmedian(dk[(p.rMeanPSFMag<19.5)&(abs(dk)<.2)]); k=(g>.3)&(g<1.2)&(m>16.5)&(m<20.5)&(abs(dk)<.06)
    p,m,g=p[k],m[k].values,g[k].values; x,y=s.w.all_world2pix(p.raMean.values,p.decMean.values,0,quiet=True); T=cKDTree(np.c_[x,y]) if len(x) else None; z=[]
    for i in range(len(x)):
        v=s.dqnear(x[i],y[i],4) if 12<x[i]<s.a.shape[1]-13 and 12<y[i]<s.a.shape[0]-13 else None
        if v is None or np.any(np.isin(v,BAD)): continue
        o=s.fit(x[i]+s.c0[0],y[i]+s.c0[1])
        if o and o['f']>50*s.rms and np.hypot(o['x']-x[i]-s.c0[0],o['y']-y[i]-s.c0[1])<1.5: z.append((m[i]+2.5*np.log10(o['f']),g[i]))
    z=np.array(z)
    if len(z)<8: return None
    ok=np.ones(len(z),bool)
    for _ in range(6): md=np.median(z[ok,0]); sg=1.4826*np.median(abs(z[ok,0]-md)); ok=abs(z[:,0]-md)<3*max(sg,.01)
    c=np.polyfit(z[ok,1]-.6,z[ok,0],1); return dict(zp=float(md),n=int(ok.sum()),scatter=float(sg),zp_at_gr06=float(c[1]),slope=float(c[0]))
def one(im,chip,band,ra0,de0,key):
    s=Im(B+f'img/decam-{chip}.image.fits'); s.gaia(W+f'cat/gaia_{chip}.csv'); x0,y0=map(float,s.w.all_world2pix(ra0,de0,0)); s.psf(x0,y0); M=s.tie(x0,y0)
    x0+=s.c0[0]; y0+=s.c0[1]; best=None                      # brightest forced fit within 1.5 arcsec of the rounded place
    for dx in np.arange(-6,6.1,.5):
        for dy in np.arange(-6,6.1,.5):
            if np.hypot(dx,dy)<=6:
                f=s.forced(x0+dx,y0+dy)
                if best is None or f>best[0]: best=(f,x0+dx,y0+dy)
    o=s.fit(best[1],best[2]); x,y=o['x'],o['y']; ra,de=s.sky(x,y); f=o['f']; J=shift_east_north(s,x,y,0,0)
    P=s.blanks(x,y); bf=np.array([s.forced(*p) for p in P]); ferr=1.4826*np.median(abs(bf-np.median(bf))); sn=f/ferr
    rng=np.random.default_rng(3); T=[]                       # planted copies, same flux, with their own photon noise
    for px,py in P:
        a=s.a; h=14; ix,iy=int(round(px)),int(round(py))
        if stamp(a,px,py,h) is None: continue
        sl=(slice(iy-h,iy+h+1),slice(ix-h,ix+h+1)); keep=a[sl].copy(); yy,xx=np.mgrid[sl]; m=f*moff(xx-px,yy-py,s.q,s.beta); a[sl]=keep+m+rng.normal(size=m.shape)*np.sqrt(np.clip(m,0,None)/s.gain)
        r=s.fit(px+rng.uniform(-.5,.5),py+rng.uniform(-.5,.5)); wd=s.fit(px,py,mode='width'); fr=s.fit(px,py,mode='free'); a[sl]=keep
        if r is None: continue
        e=J@[r['x']-px,r['y']-py]; T.append([e[0],e[1],r['f']/f,wd['s'] if wd else np.nan,fr['ax'] if fr else np.nan,np.nanmax(r['resid'][5:12,5:12]),r['chi2']])
    T=np.array(T); rob=lambda v:float(1.4826*np.nanmedian(abs(v-np.nanmedian(v)))); ce=np.array([rob(T[:,0]),rob(T[:,1])])
    w=s.fit(x,y,mode='width'); fr=s.fit(x,y,mode='free'); o10=s.fit(x,y,h=10); o6=s.fit(x,y,h=6); d=J@[o10['x']-x,o10['y']-y]; d6=J@[o6['x']-x,o6['y']-y]
    edge=float(min(x,y,s.a.shape[1]-1-x,s.a.shape[0]-1-y)); v=s.dqnear(x,y,4); codes={NAMES.get(int(c),str(c)):int((v==c).sum()) for c in np.unique(v) if c}
    v8=s.dqnear(x,y,8); codes8={NAMES.get(int(c),str(c)):int((v8==c).sum()) for c in np.unique(v8) if c}
    # colour refraction: slope of the Gaia residual along the zenith direction against BP-RP, and the plain estimate
    R,e=s.te; lat=np.radians(-30.169661); lst=s.t.sidereal_time('apparent',longitude=-70.80642).radian; H=lst-np.radians(ra); dd=np.radians(de); par=np.arctan2(np.sin(H),np.tan(lat)*np.cos(dd)-np.sin(dd)*np.cos(H)); sky=(J@e.T).T; al=sky[:,0]*np.sin(par)+sky[:,1]*np.cos(par)
    k=np.isfinite(R[:,4])&(R[:,4]>.5)&(R[:,4]<3); cf,cv=np.polyfit(R[k,4],al[k],1,cov=True); mc=float(np.median(R[k,4])); shift=float(cf[0]*(0.95-mc)); tz=np.sqrt(s.air**2-1); per={'g':.030,'r':.010,'i':.004,'z':.002}[band]; plain=per*tz*(0.95-mc)
    dcr=0.5*max(abs(shift) if abs(cf[0])>2*np.sqrt(cv[0,0]) else 0,abs(plain)) if (band in 'gr' and s.air>1.2) else 0.
    dc=np.abs([dcr*np.sin(par),dcr*np.cos(par)]); te=np.maximum(np.array(M['linear']['err_arcsec']),np.array(M['quadratic']['err_arcsec']))
    te=np.abs(J/s.scale)@te if False else te; TE=np.sqrt(((J/s.scale)**2)@(te**2)); ed=np.abs(d)/2 if edge<30 else np.zeros(2)
    tot=np.sqrt(ce**2+TE**2+dc**2+.02**2+ed**2); alt={n:(J@(np.array(s.c0)-np.array(M[n]['shift_px']))).tolist() for n in('quadratic','shift_near')}
    pm=psmag(s,W+f'cat/ps_{chip}.csv',band,f); ls=fits.open(W+f'cat/ls_{key}.fits')[1].data; ds=np.hypot((ls['ra']-ra)*np.cos(np.radians(de)),ls['dec']-de)*3600; near=[dict(sep=round(float(ds[i]),2),dra=round(float((ls['ra'][i]-ra)*np.cos(np.radians(de))*3600),2),ddec=round(float((ls['dec'][i]-de)*3600),2),**{b:round(float(22.5-2.5*np.log10(max(ls['flux_'+b][i],1e-3))),2) for b in 'griz'}) for i in np.argsort(ds)[:4] if ds[i]<6]
    mag=None if pm is None else pm['zp']-2.5*np.log10(f); q=lambda c,z:float(np.nanmean(T[:,c]>=z))
    out=dict(image=im,chip=chip,band=band,key=key,utc_mid=s.t.isot+'Z',mjd=float(s.t.mjd),dateobs=s.h['DATE-OBS'],openshut=s.h.get('OPENSHUT'),mjdend_mid_s=float((s.h['MJD-END']-s.t.mjd)*86400-s.h['EXPTIME']/2),exptime_s=s.h['EXPTIME'],airmass=s.air,program=s.h['PROPID'],expnum=s.h['EXPNUM'],
      x=x,y=y,ra=ra,dec=de,sn=float(sn),flux=float(f),ferr=float(ferr),blank_median=float(np.median(bf)),nblank=len(P),cent_err=ce.tolist(),plant_bias=[float(np.median(T[:,0])),float(np.median(T[:,1]))],tie_err=TE.tolist(),dcr_err=dc.tolist(),edge_err=ed.tolist(),rms=tot.tolist(),
      dcr=dict(slope_arcsec_per_mag=float(cf[0]),slope_err=float(np.sqrt(cv[0,0])),est_shift=shift,plain_shift=float(plain),star_colour=mc,parallactic_deg=float(np.degrees(par))),
      width=float(w['s']),axis=float(fr['ax']),fwhm_free=float(fr['fwhm']),star_fwhm_px=float(s.fwhm),star_axis=float(s.ax),beta=float(s.beta),npsf=s.npsf,plant_width_5_95=np.nanpercentile(T[:,3],[5,95]).tolist(),plant_axis_95=float(np.nanpercentile(T[:,4],95)),frac_plants_axis=q(4,fr['ax']),frac_plants_width=q(3,w['s']),
      chi2=float(o['chi2']),frac_plants_chi2=q(6,o['chi2']),maxpix=float(np.nanmax(o['resid'][5:12,5:12])),frac_plants_maxpix=q(5,float(np.nanmax(o['resid'][5:12,5:12]))),box10=d.tolist(),box6=d6.tolist(),edge=edge,flags4=codes,flags8=codes8,n_gaia=s.nst,scatter=[float(z) for z in s.sc],tie=M,alt_tie=alt,phot=pm,mag=mag,mag_err=None if pm is None else float(np.hypot(1.0857/sn,pm['scatter']/np.sqrt(pm['n']))),near=near)
    np.save(W+f'st_{chip}.npy',s.a[max(int(y)-20,0):int(y)+21,max(int(x)-20,0):int(x)+21]); return out
if __name__=='__main__':
    want=sys.argv[1:]
    for a in L:
        if want and a[1] not in want: continue
        t0=time.time()
        try: r=one(*a); json.dump(r,open(W+f'm_{a[1]}.json','w'),indent=1)
        except Exception as e:
            import traceback; traceback.print_exc(); continue
        print(a[0],a[2],'%.7f %.7f SN %.1f w %.2f ax %.2f (95%% %.2f, frac %.2f) edge %.0f'%(r['ra'],r['dec'],r['sn'],r['width'],r['axis'],r['plant_axis_95'],r['frac_plants_axis'],r['edge']),'cent',np.round(r['cent_err'],3),'tie',np.round(r['tie_err'],3),'dcr',np.round(r['dcr_err'],3),'tot',np.round(r['rms'],3),'n',r['n_gaia'],np.round(r['scatter'],3),'mag',r['mag'],r['mag_err'],'flags',r['flags4'],r['flags8'],'maxpix %.1f'%r['maxpix'],'near',r['near'][:2],'%.0fs'%(time.time()-t0),flush=True)
