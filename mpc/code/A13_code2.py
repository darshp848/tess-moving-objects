#!/usr/bin/env python3
"""CODE 2 (independent, blind) for object A13.
Input: rounded places in mpc/inputs/A13_exposures.csv, images and Gaia DR3 / PS1 DR2 tables in WORK.
Usage: A13_code2.py measure <index> | join
Star shape: elliptical Moffat plus a stacked residual table (3x oversampled) from stars of the same chip.
Tie: header plate solution plus a polynomial fitted to Gaia DR3; order and star region chosen by
leave-one-out scatter of the stars near the place, never by the object."""
import sys,os,csv,json,glob,warnings
import numpy as np, sep
from astropy.io import fits
from astropy.wcs import WCS
from scipy.optimize import least_squares
from scipy.ndimage import map_coordinates,gaussian_filter,spline_filter
from scipy.spatial import cKDTree
warnings.filterwarnings('ignore'); sep.set_extract_pixstack(3000000)
WORK='/tmp/w/A13_c2'; REPO='/home/user/tess-moving-objects'
D2R=np.pi/180
GAIN={'90prime':1.4}
def load(row):
    cam,n=row['image'].split(); num=n.split('-')[0]
    if cam=='cfht': f=f'{WORK}/dl/cfht-{num}.fits'; dqf=None
    else:
        ccd=n.split('-')[1]; f=f'{WORK}/dl/{cam}-{num}-{ccd}.image-data.fits'; dqf=f.replace('image-data','dq-data')
    h=fits.open(f); hd=h[0].header.copy()
    for x in h[1:]: hd.extend(x.header,unique=True)
    ext=[x for x in h if x.header.get('NAXIS')==2][0]
    im=ext.data.astype(np.float64); w=WCS(ext.header)
    if dqf:
        dq=[x for x in fits.open(dqf) if x.header.get('NAXIS')==2][0].data; bad=(dq!=0)
    else: bad=(im<=0)|(im>0.9*hd['SATURATE'])
    bad|=~np.isfinite(im); im[bad&~np.isfinite(im)]=0
    exp=float(hd['EXPTIME']); g=float(hd.get('GAIN',GAIN.get(cam,1.5)))
    if cam!='cfht': g*=exp   # counts/s
    return cam,im,bad,w,hd,exp,g
def gaia(mjd,ra0,dec0,rad=0.42):
    out=[]
    for f in sorted(glob.glob(WORK+'/gaia_*.csv')):
        if f.endswith('_a.csv'): continue
        a=np.genfromtxt(f,delimiter=',',skip_header=1)
        s=(np.hypot((a[:,1]-ra0)*np.cos(dec0*D2R),a[:,2]-dec0)<rad); out.append(a[s])
    a=np.vstack(out); _,i=np.unique(a[:,0],return_index=True); 
    # float ids can collide: unique on position instead
    _,i=np.unique(np.round(a[:,1:3],7),axis=0,return_index=True); a=a[i]
    from jplephem.spk import SPK
    k=SPK.open('/tmp/w/eph/de440s.bsp'); jd=mjd+2400000.5+69e0/86400
    E=(k[0,3].compute(jd)+k[3,399].compute(jd))/149597870.7
    t=(jd-2457389.0)/365.25   # epoch 2016.0
    ra,dec=a[:,1],a[:,2]; plx,pmr,pmd=[np.nan_to_num(a[:,j]) for j in (5,6,7)]
    plx=np.where(plx>0,plx,0); cr,sr,cd,sd=np.cos(ra*D2R),np.sin(ra*D2R),np.cos(dec*D2R),np.sin(dec*D2R)
    dr=pmr*t+plx*(E[0]*sr-E[1]*cr); dd=pmd*t+plx*(E[0]*cr*sd+E[1]*sr*sd-E[2]*cd)
    has=np.isfinite(a[:,6])
    ra=ra+dr/3.6e6/cd; dec=dec+dd/3.6e6
    ok=has&(np.nan_to_num(a[:,10],nan=9)<1.4)
    return ra,dec,a[:,8],ok
def tan(ra,dec,r0,d0):
    ra,dec,r0,d0=[np.asarray(v)*D2R for v in (ra,dec,r0,d0)]
    c=np.sin(d0)*np.sin(dec)+np.cos(d0)*np.cos(dec)*np.cos(ra-r0)
    return (np.cos(dec)*np.sin(ra-r0)/c/D2R*3600,(np.cos(d0)*np.sin(dec)-np.sin(d0)*np.cos(dec)*np.cos(ra-r0))/c/D2R*3600)
def untan(x,y,r0,d0):
    x,y=x/3600*D2R,y/3600*D2R; r0,d0=r0*D2R,d0*D2R; den=np.cos(d0)-y*np.sin(d0)
    return (r0+np.arctan2(x,den))/D2R,np.arctan2(np.sin(d0)+y*np.cos(d0),np.hypot(x,den))/D2R
OS=3
class PSF:
    def __init__(s,p,R): s.p=p; s.R=R; s.n=2*R*OS+1; s.tab=np.zeros((s.n,s.n)); s.co=s.tab; s.norm=1; s.norm=s.raw(*s.grid(),1).sum()
    def grid(s): a=np.arange(-s.R,s.R+1.); return np.meshgrid(a,a)
    def raw(s,dx,dy,w):
        a,b,c,beta=s.p; dx,dy=dx/w,dy/w
        m=(1+a*dx*dx+b*dy*dy+c*dx*dy)**-beta
        t=map_coordinates(s.co,[(dy+s.R)*OS,(dx+s.R)*OS],order=3,mode='constant',prefilter=False)
        return (m+t)/w**2
    def __call__(s,dx,dy,w=1.): return s.raw(dx,dy,w)/s.norm
    def fwhm(s):
        r=np.linspace(0,s.R-1,400); th=np.linspace(0,np.pi,12,endpoint=False); o=[]
        for t in th:
            v=(s(r*np.cos(t),r*np.sin(t))+s(-r*np.cos(t),-r*np.sin(t)))/2; o.append(2*np.interp(-v[0]/2,-v,r))
        return float(np.mean(o))
def stamp(im,x,y,R):
    ix,iy=int(round(x)),int(round(y))
    if ix-R<0 or iy-R<0 or ix+R>=im.shape[1] or iy+R>=im.shape[0]: return None
    yy,xx=np.mgrid[iy-R:iy+R+1,ix-R:ix+R+1]
    return im[iy-R:iy+R+1,ix-R:ix+R+1],xx,yy
def fitpos(im,bad,rms,g,psf,x,y,R,width=False,maxmove=None):
    s=stamp(im,x,y,R)
    if s is None: return None
    d,xx,yy=s; b=bad[yy,xx]; m=(np.hypot(xx-x,yy-y)<=R+.3)&~b
    if m.sum()<8: return None
    def lin(p,sig):
        P=psf(xx-p[0],yy-p[1],p[2] if width else 1.)[m]/sig; o=1/sig
        A=np.c_[P,o]; c,*_=np.linalg.lstsq(A,d[m]/sig,rcond=None); return c,(A@c-d[m]/sig)
    sig=np.full(m.sum(),rms); mm=maxmove or 1.5
    p=np.array([x,y]+([1.] if width else []))
    lo=[x-mm,y-mm]+([.3] if width else []); hi=[x+mm,y+mm]+([4.] if width else [])
    for it in range(2):
        r=least_squares(lambda q:lin(q,sig)[1],p,bounds=(lo,hi),x_scale=[.1,.1]+([.1] if width else []),diff_step=1e-4); p=r.x; c,_=lin(p,sig)
        sig=np.sqrt(rms**2+np.clip(c[0]*psf(xx-p[0],yy-p[1])[m],0,None)/g)
    c,res=lin(p,sig); chi=(res**2).sum()/(m.sum()-4)
    return dict(x=p[0],y=p[1],w=p[2] if width else 1.,f=c[0],b=c[1],chi=chi,xx=xx,yy=yy,d=d,m=m)
def forced(im,bad,psf,x,y,R):
    s=stamp(im,x,y,R)
    if s is None: return np.nan
    d,xx,yy=s; m=(np.hypot(xx-x,yy-y)<=R+.3)&~bad[yy,xx]
    if m.sum()<8: return np.nan
    P=psf(xx-x,yy-y)[m]; A=np.c_[P,np.ones(m.sum())]
    return np.linalg.lstsq(A,d[m],rcond=None)[0][0]
def search(im,bad,rms,g,psf,x,y,R,rad):
    st=max(.7,psf.step); n=int(np.ceil(rad/st)); best=(-1e99,x,y)
    for i in range(-n,n+1):
        for j in range(-n,n+1):
            if np.hypot(i,j)*st<=rad:
                f=forced(im,bad,psf,x+i*st,y+j*st,R)
                if f>best[0]: best=(f,x+i*st,y+j*st)
    return fitpos(im,bad,rms,g,psf,best[1],best[2],R)
def mad(v): v=np.asarray(v); return 1.4826*np.nanmedian(np.abs(v-np.nanmedian(v)))
def terms(x,y,o):
    return np.stack([x**i*y**j for i in range(o+1) for j in range(o+1-i)],-1)
def measure(k):
    row=list(csv.DictReader(open(f'{REPO}/mpc/inputs/A13_exposures.csv')))[k]
    ra0,dec0=float(row['ra_approx']),float(row['dec_approx'])
    cam,im,bad,w,hd,exp,g=load(row); mjd=float(hd['MJD-OBS'])+exp/2/86400
    from astropy.time import Time
    utc=Time(mjd,format='mjd',scale='utc').isot
    bk=sep.Background(im.copy(order='C'),mask=bad,bw=64,bh=64); im=im-bk.back()
    x0,y0=[float(v) for v in w.all_world2pix(ra0,dec0,0)]; ny,nx=im.shape
    e=1.; sc=np.hypot(*[v for v in tan(*w.all_pix2world(x0+1,y0,0),*w.all_pix2world(x0,y0,0))])
    ix,iy=int(x0),int(y0); loc=np.s_[max(0,iy-150):iy+150,max(0,ix-150):ix+150]
    rms=mad(im[loc][~bad[loc]])
    obj=sep.extract(im,3.,err=bk.globalrms,mask=bad,minarea=4)
    gr,gd,gm,gok=gaia(mjd,ra0,dec0); gx,gy=w.all_world2pix(gr,gd,0)
    ins=(gx>15)&(gy>15)&(gx<nx-15)&(gy<ny-15); gr,gd,gm,gok,gx,gy=[v[ins] for v in (gr,gd,gm,gok,gx,gy)]
    T=cKDTree(np.c_[obj['x'],obj['y']]); br=obj['flux']>np.percentile(obj['flux'],60)
    # shift of header solution
    dd,ii=T.query(np.c_[gx,gy],distance_upper_bound=5/sc)
    q=np.isfinite(dd)&(gm<20); H,xe,ye=np.histogram2d(obj['x'][ii[q]]-gx[q],obj['y'][ii[q]]-gy[q],bins=int(20/sc),range=[[-5/sc,5/sc]]*2)
    a,b=np.unravel_index(H.argmax(),H.shape); sx,sy=(xe[a]+xe[a+1])/2,(ye[b]+ye[b+1])/2
    dd,ii=T.query(np.c_[gx+sx,gy+sy],distance_upper_bound=1.2/sc); q=np.isfinite(dd)
    gr,gd,gm,gok,ii=[v[q] for v in (gr,gd,gm,gok,ii)]; ox,oy=obj['x'][ii],obj['y'][ii]
    nn=T.query(np.c_[ox,oy],k=2)[0][:,1]*sc
    pk=obj['peak'][ii]; clean=np.array([not bad[int(y)-3:int(y)+4,int(x)-3:int(x)+4].any() for x,y in zip(ox,oy)])
    satl=0.6*(hd['SATURATE']/(1 if cam=='cfht' else exp))
    good=gok&clean&(pk<satl)&(nn>4.)&(pk>8*rms)
    # star shape: stars nearest the place
    R0=int(round(4.5/sc)) if cam=='90prime' else int(round(4./sc)); R0=max(R0,8)
    dist=np.hypot(ox-x0,oy-y0); c=np.where(good&(pk>25*rms)&(nn>5.5))[0]; c=c[np.argsort(dist[c])][:60]
    fw=[]
    for i in c: fw.append(obj['a'][ii[i]]*2.355)
    f0=np.median(fw); ps=[]
    for i in c:
        s=stamp(im,ox[i],oy[i],R0)
        if s is None: ps.append(None); continue
        d,xx,yy=s
        fn=lambda p:((p[5]*(1+p[2]*(xx-p[0])**2+p[3]*(yy-p[1])**2+p[4]*(xx-p[0])*(yy-p[1]))**-2.8+p[6]-d)/np.sqrt(rms**2+np.clip(d,0,None)/g)).ravel()
        a0=(2**(1/2.8)-1)*4/f0**2
        try: r=least_squares(fn,[ox[i],oy[i],a0,a0,0,d.max(),0],x_scale=[.1,.1,a0/5,a0/5,a0/5,d.max()/10,rms],loss='soft_l1',max_nfev=60); ps.append(r.x)
        except Exception: ps.append(None)
    k2=[j for j in range(len(c)) if ps[j] is not None]; P=np.array([ps[j] for j in k2]); c=c[k2]
    med=np.median(P[:,2:5],0); ok=np.all(np.abs(P[:,2:5]-med)<4*np.array([mad(P[:,j]) for j in (2,3,4)])+1e-9,1); c=c[ok]
    psf=PSF((*med,2.8),R0)
    pos=[(ox[i],oy[i]) for i in c]
    for it in range(4):
        num=np.zeros((psf.n,psf.n)); den=num.copy(); npos=[]
        for (x,y) in pos:
            r=fitpos(im,bad,rms,g,psf,x,y,R0)
            if r is None: npos.append((x,y)); continue
            npos.append((r['x'],r['y'])); res=((r['d']-r['b'])/r['f']-psf(r['xx']-r['x'],r['yy']-r['y']))*psf.norm
            u=np.round((r['xx']-r['x']+R0)*OS).astype(int); v=np.round((r['yy']-r['y']+R0)*OS).astype(int)
            wt=1/(rms**2+np.clip(r['d'],0,None)/g)*r['f']**2; lim=4*mad(res)+.03
            m=(u>=0)&(v>=0)&(u<psf.n)&(v<psf.n)&(np.abs(res)<lim)&~bad[r['yy'],r['xx']]
            np.add.at(num,(v[m],u[m]),(res*wt)[m]); np.add.at(den,(v[m],u[m]),wt[m])
        S=1.0; tb=gaussian_filter(num,S)/np.maximum(gaussian_filter(den,S),1e-30); G=np.arange(psf.n)/OS-R0; rr=np.hypot(*np.meshgrid(G,G))
        psf.tab=psf.tab+tb*np.clip((R0-rr)/2,0,1); psf.co=spline_filter(psf.tab,3); psf.norm=1; psf.norm=psf.raw(*psf.grid(),1).sum(); pos=npos
    fwhm=psf.fwhm(); psf.step=fwhm/3.6; R=int(np.ceil(1.6*fwhm)); R=min(max(R,4),R0)
    # all tie stars with the same shape
    st=[]
    for i in np.where(good&(gm<20.8))[0]:
        r=fitpos(im,bad,rms,g,psf,ox[i],oy[i],R)
        if r is None: continue
        sn=r['f']/(rms*np.sqrt(1/np.sum(psf(*psf.grid())**2))+np.sqrt(max(r['f'],0)/g)); 
        if sn>25: st.append((r['x'],r['y'],gr[i],gd[i],gm[i],r['f'],sn))
    st=np.array(st); r0,d0=[float(v) for v in w.all_pix2world(x0,y0,0)]
    def sky(x,y): return tan(*w.all_pix2world(x,y,0),r0,d0)
    hx,hy=sky(st[:,0],st[:,1]); tx,ty=tan(st[:,2],st[:,3],r0,d0); DX=np.c_[tx-hx,ty-hy]
    X=(st[:,0]-x0)/1000; Y=(st[:,1]-y0)/1000; rho=np.hypot(X,Y); keep=np.ones(len(X),bool)
    for it in range(8):
        A=terms(X,Y,3); cf=np.linalg.lstsq(A[keep],DX[keep],rcond=None)[0]; rs=DX-A@cf
        nk=np.all(np.abs(rs)<3.5*np.array([mad(rs[keep,0]),mad(rs[keep,1])]),1)
        if (nk==keep).all(): break
        keep=nk
    Xk,Yk,Dk,rk=X[keep],Y[keep],DX[keep],rho[keep]
    rtest=max(1.0,np.sort(rk)[min(39,len(rk)-1)]); test=rk<=rtest; cand=[]
    for reg in (99,2.5,1.5,1.0):
        sel=rk<=max(reg,rtest)
        if reg<99 and max(reg,rtest)>rk.max(): continue
        for o in range(0,5):
            A=terms(Xk[sel],Yk[sel],o); n,m_=A.shape
            if n<max(15,2.5*m_): continue
            iA=np.linalg.pinv(A); lev=np.einsum('ij,ji->i',A,iA); r=Dk[sel]-A@(iA@Dk[sel]); loo=r/(1-lev)[:,None]
            t=test[sel]; s=np.sqrt((loo[t]**2).mean(0)); cand.append(dict(region=float(max(reg,rtest)*1000) if reg<99 else 0.,order=o,n=int(n),loo_ra=float(s[0]),loo_dec=float(s[1]),tot=float(np.hypot(*s))))
    mn=min(z['tot'] for z in cand); pick=min([z for z in cand if z['tot']<1.02*mn],key=lambda z:(z['order'],-z['n']))
    sel=np.ones(len(Xk),bool) if pick['region']==0 else rk<=pick['region']/1000
    A=terms(Xk[sel],Yk[sel],pick['order']); iA=np.linalg.pinv(A); cf=iA@Dk[sel]; rs=Dk[sel]-A@cf; dof=len(A)-A.shape[1]
    s=np.sqrt((rs**2).sum(0)/dof)
    def place(x,y):
        a=terms(np.array([(x-x0)/1000]),np.array([(y-y0)/1000]),pick['order']); h=sky(x,y); d=(a@cf)[0]
        lev=float((a@np.linalg.pinv(A.T@A)@a.T)[0,0]); return h[0]+d[0],h[1]+d[1],s*np.sqrt(lev)
    # listed place in corrected pixels
    lx,ly=x0,y0; 
    for _ in range(3):
        p=place(lx,ly); q=tan(ra0,dec0,r0,d0); lx+=0; jx=np.array(sky(lx+1,ly))-np.array(sky(lx,ly)); jy=np.array(sky(lx,ly+1))-np.array(sky(lx,ly))
        dl=np.linalg.solve(np.c_[jx,jy],[q[0]-p[0],q[1]-p[1]]); lx+=dl[0]; ly+=dl[1]
    J=np.c_[jx,jy]
    # wings of brighter neighbours (at least 1.5 FWHM away) are taken off with the same star shape
    dn=np.hypot(obj['x']-lx,obj['y']-ly); nbs=[i for i in np.where((dn<R+R0)&(dn>max(1.5*fwhm,1.5/sc)))[0]]; removed=[]
    for i in sorted(nbs,key=lambda i:-obj['flux'][i]):
        q=fitpos(im,bad,rms,g,psf,obj['x'][i],obj['y'][i],R)
        s_=stamp(im,q['x'],q['y'],R0) if q and q['f']>0 else None
        if s_ is None: continue
        im[s_[2][0,0]:s_[2][-1,0]+1,s_[1][0,0]:s_[1][0,-1]+1]-=q['f']*psf(s_[1]-q['x'],s_[2]-q['y']); removed.append([float(dn[i]*sc),float(q['f'])])
    r=search(im,bad,rms,g,psf,lx,ly,R,1.5/sc)
    out=dict(k=k,image=row['image'],utc_mid=utc,mjd_mid=mjd,exptime=exp,fwhm_arcsec=fwhm*sc,pixscale=float(sc),n_psf=len(c),candidates=cand,pick=pick)
    # blank places and planted copies
    rng=np.random.default_rng(100+k); T2=cKDTree(np.c_[obj['x'],obj['y']]); blank=[]; box=500
    for t in range(200000):
        x=rng.uniform(max(R0+2,x0-box),min(nx-R0-3,x0+box)); y=rng.uniform(max(R0+2,y0-box),min(ny-R0-3,y0+box))
        if np.hypot(x-r['x'],y-r['y'])<3*fwhm: continue
        dn,ji=T2.query((x,y)); 
        if dn<2.5*fwhm+3*obj['a'][ji]: continue
        if bad[int(y)-R:int(y)+R+2,int(x)-R:int(x)+R+2].any(): continue
        blank.append((x,y))
        if len(blank)>=400: break
    bl=np.array([forced(im,bad,psf,x,y,R) for x,y in blank]); bs=mad(bl); std=np.std(bl[np.abs(bl-np.median(bl))<4*bs])
    noise=max(bs,std); sn=r['f']/noise
    fw_=fitpos(im,bad,rms,g,psf,r['x'],r['y'],R,width=True)
    off=[];wr=[];lost=0
    yy,xx=np.mgrid[-R0:R0+1,-R0:R0+1]
    for x,y in blank[:300]:
        ix,iy=int(round(x)),int(round(y)); sl=np.s_[iy-R0:iy+R0+1,ix-R0:ix+R0+1]; sv=im[sl].copy()
        mod=r['f']*psf(xx+ix-x,yy+iy-y); im[sl]+=mod+rng.normal(size=mod.shape)*np.sqrt(np.clip(mod,0,None)/g)
        a_=search(im,bad,rms,g,psf,x+rng.uniform(-.4,.4)/sc,y+rng.uniform(-.4,.4)/sc,R,1.0/sc)
        if a_ is None or np.hypot(a_['x']-x,a_['y']-y)*sc>1.0: lost+=1
        else:
            off.append(J@[a_['x']-x,a_['y']-y]); b_=fitpos(im,bad,rms,g,psf,a_['x'],a_['y'],R,width=True); wr.append(b_['w'] if b_ else np.nan)
        im[sl]=sv
    off=np.array(off); ce=[float(max(mad(off[:,j]),np.std(off[np.abs(off[:,j])<4*mad(off[:,j]),j]))) for j in (0,1)]
    altm=[]
    for z in cand:
        se=np.ones(len(Xk),bool) if z['region']==0 else rk<=z['region']/1000
        cc=np.linalg.lstsq(terms(Xk[se],Yk[se],z['order']),Dk[se],rcond=None)[0]; v=(terms(np.array([(r['x']-x0)/1000]),np.array([(r['y']-y0)/1000]),z['order'])@cc)[0]
        z['pos']=[float(t) for t in v]
    px,py,te=place(r['x'],r['y']); ra,dec=untan(px,py,r0,d0)
    # checks
    d=r['d']; model=r['f']*psf(r['xx']-r['x'],r['yy']-r['y'])+r['b']; rad=np.hypot(r['xx']-r['x'],r['yy']-r['y'])
    exc=((d-model)/np.sqrt(rms**2+np.clip(model,0,None)/g))[rad<=fwhm].max()
    nb=bad[r['yy'],r['xx']][rad<=fwhm].sum(); edge=min(r['x'],r['y'],nx-1-r['x'],ny-1-r['y'])
    dn,ji=T2.query((r['x'],r['y']),k=3); nei=[(float(a*sc),float(obj['flux'][b])) for a,b in zip(dn,ji) if a*sc>.35*fwhm*sc]
    mag=zpn=None; band=row['image'].split('-')[-1]
    pf=f'{WORK}/ps1_{k}.csv'
    if os.path.exists(pf):
        ps=list(csv.DictReader(open(pf))); fl=lambda z,n:float(z[n]) if z[n] else -999
        pr=np.array([[fl(z,'raMean'),fl(z,'decMean'),fl(z,band+'MeanPSFMag'),fl(z,'gMeanPSFMag'),fl(z,'rMeanPSFMag')] for z in ps])
        dn=np.hypot((pr[:,0]-ra)*np.cos(dec*D2R),pr[:,1]-dec)*3600; o=np.argsort(dn)[:3]; out['ps1_nearest']=[(float(dn[j]),[float(v) for v in pr[j,2:]]) for j in o]
        u=pr[(pr[:,2]>14)&(pr[:,3]>0)&(pr[:,4]>0)]; col=u[:,3]-u[:,4]; u=u[(col>.4)&(col<1.2)]
        TT=cKDTree(np.c_[u[:,0]*np.cos(dec*D2R),u[:,1]]); dq,iq=TT.query(np.c_[st[:,2]*np.cos(dec*D2R),st[:,3]],distance_upper_bound=.6/3600)
        m=np.isfinite(dq); z=u[iq[m],2]+2.5*np.log10(st[m,5]); zz=np.median(z); z=z[np.abs(z-zz)<3*mad(z)+.02]
        if len(z)>=8 and sn>0: mag=float(np.median(z)-2.5*np.log10(r['f'])); out.update(mag_err=float(1.0857/sn),zp_scatter=float(np.std(z)),n_ps1=len(z))
    v0=pick['pos']
    for z in cand: z['shift_from_chosen']=[z['pos'][0]-v0[0],z['pos'][1]-v0[1]]
    out['neighbours_removed']=removed; out['object_flux']=float(r['f'])
    sep_=np.array(tan(ra,dec,ra0,dec0))
    out.update(ra_deg=float(ra),dec_deg=float(dec),centroid_ra=ce[0],centroid_dec=ce[1],tie_ra=float(te[0]),tie_dec=float(te[1]),sn=float(sn),width_ratio=float(fw_['w']),
      width_copies_95=[float(v) for v in np.nanpercentile(wr,[2.5,97.5])],n_gaia=int(sel.sum()),gaia_rms_ra=float(s[0]),gaia_rms_dec=float(s[1]),mag=mag,band=band,
      copies=len(off),copies_lost=lost,copies_bias=[float(v) for v in np.median(off,0)],n_blank=len(bl),blank_median_over_noise=float(np.median(bl)/noise),chi2=float(r['chi']),max_excess_sigma=float(exc),masked_in_fwhm=int(nb),edge_pix=float(edge),x=float(r['x']),y=float(r['y']),
      offset_from_listed=[float(v) for v in sep_],neighbours=nei)
    json.dump(out,open(f'{WORK}/res_{k}.json','w'),indent=1)
    s_=stamp(im,r['x'],r['y'],20)
    np.savez(f'{WORK}/st_{k}.npz',d=s_[0] if s_ else np.zeros((41,41)),x=r['x'],y=r['y'],model=model,sub=d,rms=rms)
    print(k,row['image'],f"SN {sn:.1f} w {fw_['w']:.2f} fwhm {fwhm*sc:.2f} off {sep_.round(2)} cen {np.round(ce,3)} tie {te.round(3)} pick {pick['order']},{pick['region']:.0f} n {sel.sum()} rms {s.round(3)} mag {mag} exc {exc:.1f} bad {nb}",flush=True)
def join():
    pos=[];keys='image utc_mid ra_deg dec_deg centroid_ra centroid_dec tie_ra tie_dec sn width_ratio n_gaia gaia_rms_ra gaia_rms_dec mag band'.split()
    rows=list(csv.DictReader(open(f'{REPO}/mpc/inputs/A13_exposures.csv'))); non=[]
    for k,row in enumerate(rows):
        f=f'{WORK}/res_{k}.json'
        if not os.path.exists(f): non.append(dict(image=row['image'],reason='no result')); continue
        o=json.load(open(f)); lo,hi=(.7,1.4)
        if o['sn']<8: lo,hi=min(lo,o['width_copies_95'][0]),max(hi,o['width_copies_95'][1])
        n=[]
        if o['sn']<5: n.append(f"clause 1 fails: S/N {o['sn']:.1f} under 5")
        if not lo<=o['width_ratio']<=hi: n.append(f"clause 2 fails: width {o['width_ratio']:.2f} outside {lo:.2f}-{hi:.2f}")
        if o['masked_in_fwhm']: n.append(f"clause 5 fails: {o['masked_in_fwhm']} masked pixels within 1 FWHM")
        if o['edge_pix']<max(10,3*o['fwhm_arcsec']/o['pixscale']): n.append('clause 5 fails: edge')
        if o['max_excess_sigma']>5: n.append(f"clause 6 fails: pixel {o['max_excess_sigma']:.1f} sigma above star shape")
        if o['n_gaia']<15: n.append('under 15 Gaia stars')
        nr=[z for z in o['neighbours'] if z[0]<1.5*o['fwhm_arcsec']]
        if nr: n.append(f"check clause 4: detections within 1.5 FWHM {nr}")
        if hypot(*o['offset_from_listed'])>1.4: n.append('source sits at the edge of the 1.5 arcsec search circle')
        if o['neighbours_removed']: n.append(f"wings of {len(o['neighbours_removed'])} neighbour(s) taken off, nearest {min(z[0] for z in o['neighbours_removed']):.1f} arcsec")
        r={a:o[a] for a in keys}; r['ra_deg']=round(r['ra_deg'],8); r['dec_deg']=round(r['dec_deg'],8)
        for a in keys[4:]:
            if isinstance(r[a],float): r[a]=round(r[a],4)
        flag=any(('fails' in t or 'check' in t or 'under 15' in t) for t in n)
        r['note']='; '.join(n+([] if flag else ['clauses 1, 2, 5, 6 hold in this code; no detected neighbour within 1.5 FWHM']))+'; clause 3 not tested here'
        r['tie_model']=dict(order=o['pick']['order'],region_pix=o['pick']['region'],loo=[round(o['pick']['loo_ra'],4),round(o['pick']['loo_dec'],4)])
        r['candidates']=[dict(order=z['order'],region_pix=z['region'],n=z['n'],loo_total=round(z['tot'],4),shift_from_chosen=[round(t,4) for t in z['shift_from_chosen']]) for z in o['candidates']]
        for a in ('exptime','fwhm_arcsec','copies','copies_lost','copies_bias','n_blank','width_copies_95','max_excess_sigma','edge_pix','offset_from_listed','ps1_nearest','mag_err','zp_scatter','n_ps1'): r[a]=o.get(a)
        pos.append(r)
    json.dump(dict(object='A13',positions=pos,not_measured=non,remark='Errors are centroid (planted copies) and tie only; the floor of RULES.md is not added. RA errors include cos Dec. Places are relative to Gaia DR3 carried to the date.'),open(f'{REPO}/mpc/work/A13_code2.json','w'),indent=1)
from math import hypot
if __name__=='__main__':
    if sys.argv[1]=='join': join()
    else:
        for k in sys.argv[2:]:
            try: measure(int(k))
            except Exception as e:
                import traceback; traceback.print_exc(); print(k,'FAILED',e)
