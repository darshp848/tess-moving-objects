"""Independent second measurement of A19: empirical star-shape fitting + Gaia DR3 tie."""
import os,sys,json,time,warnings
import numpy as np, sep, requests
from io import StringIO
from astropy.io import fits, ascii
from astropy.wcs import WCS
from astropy.time import Time, TimeDelta
from astropy.coordinates import get_body_barycentric
from scipy.ndimage import map_coordinates, spline_filter
from scipy.optimize import least_squares
warnings.filterwarnings('ignore')
S='.'
OUT=S+'/second/A19.json'; PX=0.263
LIST="""c4d_180312_060258 decam-729408-S13 g 155.104 -13.687
c4d_180312_060456 decam-729409-S13 r 155.104 -13.687
c4d_180312_062645 decam-729420-S1 g 155.104 -13.687
c4d_180312_062843 decam-729421-S1 r 155.104 -13.687
c4d_190126_080828 decam-815947-S18 z 154.639 -16.487
c4d_190128_035636 decam-816646-N2 r 154.562 -16.494
c4d_190129_024956 decam-817040-N27 r 154.521 -16.497
c4d_190129_025055 decam-817041-S25 r 154.521 -16.497
c4d_190216_023302 decam-823875-S15 i 153.705 -16.491
c4d_200201_083517 decam-928666-N15 g 151.725 -19.261"""
def gaia(ra,dec,name):
    f=S+f'/second/A19_gaia_{name}.csv'
    if not os.path.exists(f):
        q=("SELECT source_id,ra,dec,ra_error,dec_error,pmra,pmdec,pmra_error,pmdec_error,parallax,phot_g_mean_mag,bp_rp,ruwe "
           f"FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({ra},{dec},0.18)) AND pmra IS NOT NULL AND phot_g_mean_mag<20.8")
        for k in range(8):
            try:
                r=requests.post('https://gea.esac.esa.int/tap-server/tap/sync',data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),
                    headers={'User-Agent':'astro-research-client/1.0'},timeout=60)
                if r.status_code==200 and r.text.startswith('source_id'): open(f,'w').write(r.text); break
                print('gaia',r.status_code)
            except Exception as e: print('gaia',type(e).__name__)
            time.sleep(5*(k+1))
    return ascii.read(f,format='csv',fill_values=[('','nan'),('null','nan')])
def fl(c): return np.array(np.ma.filled(np.ma.asarray(c).astype(float),np.nan))
class Shape:
    """star shape on the pixel grid, spline-evaluated; HW half width"""
    HW=14
    def __init__(s,arr): s.a=arr/arr.sum(); s.c=spline_filter(s.a,order=3)
    def at(s,yy,xx,y,x): return map_coordinates(s.c,[yy-y+s.HW,xx-x+s.HW],order=3,prefilter=False,mode='constant')
def fit(img,var,bad,P,x,y,R,free=True,xyb=None,others=()):
    """flux+sky linear, x,y by least squares, pixels within R of the start; others: fixed-place neighbours"""
    x0,y0=int(round(x)),int(round(y)); H=int(R)+1
    if x0-H<0 or y0-H<0 or x0+H>=img.shape[1] or y0+H>=img.shape[0]: return None
    yy,xx=np.mgrid[y0-H:y0+H+1,x0-H:x0+H+1]
    ok=((xx-x)**2+(yy-y)**2<=R*R)&(~bad[yy,xx])
    if ok.sum()<0.6*np.pi*R*R: return None
    yy=yy[ok].astype(float);xx=xx[ok].astype(float);ii=(yy.astype(int),xx.astype(int)); d=img[ii];w=1/np.sqrt(var[ii])
    ex=[P.at(yy,xx,b,a) for a,b in others]
    def lin(p):
        A=np.array([P.at(yy,xx,p[1],p[0]),np.ones_like(d)]+ex).T*w[:,None]
        c,*_=np.linalg.lstsq(A,d*w,rcond=None); return A@c-d*w,c
    if free:
        r=least_squares(lambda p:lin(p)[0],[x,y],diff_step=1e-3,x_scale=1.,bounds=([x-3,y-3],[x+3,y+3])); p=r.x
    else: p=(x,y)
    res,c=lin(p)
    return p[0],p[1],c[0],(res**2).sum()/max(1,len(d)-4),c[1]
def wincen(img,x,y,sig,R=10):
    for _ in range(30):
        x0,y0=int(round(x)),int(round(y)); s=np.s_[max(0,y0-R):y0+R+1,max(0,x0-R):x0+R+1]
        yy,xx=np.mgrid[s]; g=np.exp(-((xx-x)**2+(yy-y)**2)/2/sig**2)*img[s]; t=g.sum()
        dx,dy=2*(g*(xx-x)).sum()/t,2*(g*(yy-y)).sum()/t; x+=dx;y+=dy
        if abs(dx)+abs(dy)<1e-4: break
        if not (abs(dx)<3 and abs(dy)<3): return np.nan,np.nan
    return x,y
def moments(img,x,y,sig,R=9):
    """Gaussian-weighted second moments -> size, axis ratio"""
    x0,y0=int(round(x)),int(round(y)); s=np.s_[y0-R:y0+R+1,x0-R:x0+R+1]; yy,xx=np.mgrid[s]
    g=np.exp(-((xx-x)**2+(yy-y)**2)/2/sig**2)*img[s]; t=g.sum()
    a,b,c=(g*(xx-x)**2).sum()/t,(g*(yy-y)**2).sum()/t,(g*(xx-x)*(yy-y)).sum()/t
    r=np.hypot((a-b)/2,c);m=(a+b)/2
    return np.sqrt(max(m,0)),np.sqrt(max(m-r,0)/(m+r))
EDGE={'decam-729408-S13':(2033.3,2373.8),'decam-729409-S13':(2034.7,2374.)}
EC=2032 # first masked column at the high-x side; columns EC..EC+10 are used after levelling
def run(line,nplant=250,edgecal=False):
    image,chip,band,ra0,dec0=line.split(); ra0=float(ra0);dec0=float(dec0); rng=np.random.default_rng(19)
    h=fits.open(f'{S}/img/{chip}.image.fits'); hd=h[0].header.copy(); [hd.set(k,h[-1].header[k]) for k in ('FWHM','GAINA','SATURATE') if k in h[-1].header]; edge=chip in EDGE or edgecal; raw=h[-1].data.astype(float)
    dq=fits.open(f'{S}/img/{chip}.dq.fits')[-1].data; w=WCS(h[-1].header)
    ny,nx=raw.shape; exp=hd['EXPTIME']; t0=Time(hd['DATE-OBS'],scale='utc'); mid=t0+TimeDelta(exp/2,format='sec')
    opn=(Time(hd['OPENSHUT'],scale='utc')-t0).sec; end=(Time(hd['MJD-END'],format='mjd',scale='utc')-t0).sec
    bad=(dq>0)|~np.isfinite(raw); raw[~np.isfinite(raw)]=np.nanmedian(raw)
    bk=sep.Background(raw.copy(order='C'),mask=bad,bw=64,bh=64); img=raw-bk.back(); 
    rms=bk.rms(); gain=hd.get('GAINA') or 3.6; nx0=nx
    if edge:
        rdn=6.3/gain
        for c in range(EC,EC+10):
            inner=np.median(raw[:,EC-14:EC-2],axis=1); k=np.median(raw[:,c])/np.median(inner)
            lev=np.array([np.median(raw[max(0,y-60):y+61,c]) for y in range(0,ny,20)]); lev=np.interp(np.arange(ny),np.arange(0,ny,20),lev)
            img[:,c]=(raw[:,c]-lev)/k; rms[:,c]=rms[:,EC-20]/np.sqrt(k)
            if abs(k-1)<0.4: bad[:,c]=(dq[:,c]>1)
        pad=lambda a,v: np.concatenate([a,np.full((ny,30),v,a.dtype)],1)
        img=pad(img,0.);bad=pad(bad,True);raw=pad(raw,0.);dq=pad(dq,0); rms=np.concatenate([rms,np.repeat(rms[:,-1:],30,1)],1); nx=nx+30
    var=rms**2+np.clip(img,0,None)/gain
    filt=np.exp(-(np.mgrid[-3:4,-3:4]**2).sum(0)/2/1.6**2)
    ob,seg=sep.extract(img.copy(order='C'),1.3,err=rms,mask=bad,minarea=5,filter_kernel=filt,segmentation_map=True,deblend_cont=0.002)
    # Gaia -> pixels
    cra,cdec=w.all_pix2world([[nx/2,ny/2]],0)[0]; g=gaia(cra,cdec,chip)
    G={k:fl(g[k]) for k in ['ra','dec','ra_error','dec_error','pmra','pmdec','pmra_error','pmdec_error','parallax','phot_g_mean_mag','bp_rp','ruwe']}
    dt=(mid.tdb.jyear-2016.0); e=get_body_barycentric('earth',mid).xyz.to_value('au')
    a,d=np.radians(G['ra']),np.radians(G['dec']); plx=np.nan_to_num(G['parallax']).clip(0)
    fa=e[0]*np.sin(a)-e[1]*np.cos(a); fd=e[0]*np.cos(a)*np.sin(d)+e[1]*np.sin(a)*np.sin(d)-e[2]*np.cos(d)
    dec=G['dec']+(G['pmdec']*dt+plx*fd)/3.6e6; ra=G['ra']+(G['pmra']*dt+plx*fa)/3.6e6/np.cos(d)
    ge=np.array([np.hypot(G['ra_error'],G['pmra_error']*dt),np.hypot(G['dec_error'],G['pmdec_error']*dt)])/1000
    px,py=w.all_world2pix(ra,dec,0,quiet=True).T if False else w.all_world2pix(np.c_[ra,dec],0,quiet=True).T
    m=G['phot_g_mean_mag']; inn=(px>25)&(px<nx0-25)&(py>25)&(py<ny-25)&(G['ruwe']<1.4)
    # coarse shift header -> Gaia by offset histogram
    br=inn&(m<20); D=[]
    for i in np.where(br)[0]:
        q=np.hypot(ob['x']-px[i],ob['y']-py[i])<20; D+=list(zip(ob['x'][q]-px[i],ob['y'][q]-py[i]))
    D=np.array(D); cnt=[(np.hypot(*(D-z).T)<2).sum() for z in D]; z=D[np.argmax(cnt)]; sh=np.median(D[np.hypot(*(D-z).T)<2],0)
    ast=[]
    for i in np.where(inn)[0]:
        r=np.hypot(ob['x']-px[i]-sh[0],ob['y']-py[i]-sh[1]); j=np.argmin(r)
        if r[j]<3 and np.sort(r)[1]>11 and ob['a'][j]/ob['b'][j]<1.5:
            x,y=ob['x'][j],ob['y'][j]; X,Y=int(round(x)),int(round(y))
            if X<17 or Y<17 or X>nx0-18 or Y>ny-18 or bad[Y-6:Y+7,X-6:X+7].any(): continue
            ast.append((i,x,y,ob['peak'][j],ob['flux'][j]))
    A=np.array(ast); gi=A[:,0].astype(int); sat=min(hd.get('SATURATE',45000),45000)
    fw=hd.get('FWHM') or 4.; sig=fw/2.355
    # star shape: median of centred, scaled star stamps
    snr=A[:,4]/(np.median(rms)*2*np.sqrt(np.pi)*sig); use=(A[:,3]<0.6*sat)&(snr>60)
    # clip on size
    sz=np.array([moments(img,x,y,sig) for x,y in A[:,1:3]]); ms=np.median(sz[use],0); mad=1.48*np.median(abs(sz[use]-ms),0)
    use&=(abs(sz-ms)<4*mad+0.02).all(1); us=np.where(use)[0]; us=us[np.argsort(-snr[us])][:60]
    HW=Shape.HW; gy,gx=np.mgrid[-HW:HW+1,-HW:HW+1].astype(float); cen=np.array([wincen(img,x,y,sig) for x,y in A[us,1:3]]); flx=A[us,4].copy(); P=None
    for it in range(5):
        st=[]
        for (x,y),f in zip(cen,flx):
            if not np.isfinite(x) or x<HW+4 or y<HW+4 or x>nx-HW-5 or y>ny-HW-5: st.append(np.full(gx.shape,np.nan)); continue
            X,Y=int(round(x)),int(round(y)); c=img[Y-HW-3:Y+HW+4,X-HW-3:X+HW+4]
            v=map_coordinates(c,[gy+HW+3+y-Y,gx+HW+3+x-X],order=3); st.append((v-np.median(v[np.hypot(gy,gx)>HW-2]))/f)
        st=np.array(st); st/=np.nansum(np.where(np.hypot(gy,gx)<6,st,0),axis=(1,2))[:,None,None]
        p=np.nanmedian(st,0); p*=np.clip((HW-np.hypot(gy,gx))/3,0,1)
        # pin the shape's own centre to the middle so iterations do not walk
        cx,cy=wincen(p,HW,HW,sig); p=map_coordinates(p,[gy+cy,gx+cx],order=3); P=Shape(p)
        new=[fit(img,var,bad,P,x,y,2*fw) if np.isfinite(x) else None for x,y in cen]
        cen=np.array([n[:2] if n else (np.nan,np.nan) for n in new]); flx=np.array([n[2] if n else np.nan for n in new])
    neff=1/(P.a**2).sum(); R=max(5.,1.6*fw)
    # measure all Gaia stars with that shape
    rows=[]
    for k,(i,x,y,pk,f) in enumerate(A):
        if pk>0.8*sat: continue
        q=fit(img,var,bad,P,x,y,R)
        if q is None or np.hypot(q[0]-x,q[1]-y)>1.5 or q[2]<=0: continue
        wx,wy=wincen(img,q[0],q[1],sig); s_=q[2]/np.sqrt(neff*np.median(rms)**2+q[2]/gain)
        rows.append((int(i),q[0],q[1],q[2],q[3],s_,wx,wy))
    T=np.array(rows); ii=T[:,0].astype(int)
    c0=np.array([ra[ii].mean(),dec[ii].mean()]); cd=np.cos(np.radians(c0[1]))
    def solve(X,Y,order,excl=None):
        s=w.all_pix2world(np.c_[X,Y],0); r=np.array([(ra[ii]-s[:,0])*np.cos(np.radians(dec[ii])),dec[ii]-s[:,1]])*3600
        u,v=(X-nx/2)/2000,(Y-ny/2)/2000
        def B(u,v): return np.array([u**a*v**b for a in range(order+1) for b in range(order+1-a)]).T
        M=B(u,v); ce=0.75*fw*PX/np.clip(T[:,5],3,None)*1.0; ok=np.isfinite(X)&(ce<0.05)
        for _ in range(12):
            C=[];cov=[];res=[];
            for ax in (0,1):
                W=1/np.sqrt(ce**2+ge[ax][ii]**2+0.012**2); c,*_=np.linalg.lstsq(M[ok]*W[ok,None],r[ax][ok]*W[ok],rcond=None)
                C.append(c); res.append(r[ax]-M@c); cov.append(np.linalg.inv((M[ok]*W[ok,None]).T@(M[ok]*W[ok,None])))
            res=np.array(res); sc=1.48*np.median(abs(res[:,ok]),1); nk=np.isfinite(X)&(ce<0.05)&(abs(res[0])<max(3.5*sc[0],.02))&(abs(res[1])<max(3.5*sc[1],.02))
            if (nk==ok).all(): break
            ok=nk
        def sky(x,y):
            s=w.all_pix2world([[x,y]],0)[0]; b=B(np.array([(x-nx/2)/2000]),np.array([(y-ny/2)/2000]))[0]
            dd=s[1]+b@C[1]/3600; return s[0]+b@C[0]/3600/np.cos(np.radians(dd)),dd,np.sqrt([b@cov[0]@b,b@cov[1]@b])
        # leave-one-out residuals for kept stars
        loo=res.copy()
        for ax in (0,1):
            W2=1/(ce**2+ge[ax][ii]**2+0.012**2); lev=np.einsum('ij,jk,ik->i',M,cov[ax],M)*W2; loo[ax]=np.where(ok,res[ax]/(1-np.minimum(lev,.9)),res[ax])
        return sky,ok,res,loo,ce
    order=2 if len(T)>=40 else 1
    sky,ok,res,loo,ce=solve(T[:,1],T[:,2],order)
    if edgecal:
        E=[]
        for i in np.where((px>EC-40)&(px<EC+7)&(py>25)&(py<ny-25)&(m<20.7)&(m>16)&(G['ruwe']<1.4))[0]:
            s0=(px[i]+sh[0],py[i]+sh[1]); j=np.argmin(np.hypot(ob['x']-s0[0],ob['y']-s0[1])) 
            if np.hypot(ob['x'][j]-s0[0],ob['y'][j]-s0[1])>3 or np.sum(np.hypot(ob['x']-s0[0],ob['y']-s0[1])<11)>1: continue
            if ob['peak'][j]>.6*sat: continue
            q=fit(img,var,bad,P,ob['x'][j],ob['y'][j],R)
            if q is None or q[2]<=0: continue
            sk=sky(q[0],q[1]); er=0.75*fw*PX/(q[2]/np.sqrt(neff*np.median(rms)**2+q[2]/gain))
            dr,dd=(sk[0]-ra[i])*np.cos(np.radians(dec[i])),sk[1]-dec[i]
            E.append((float(q[0]),float(q[1]),float(dr*3600),float(dd*3600),float(np.hypot(er,ge[1][i])),float(m[i])))
        return E
    # the source
    x1,y1=w.all_world2pix([[ra0,dec0]],0)[0]+sh
    near=[(float(o['x']),float(o['y']),float(o['flux'])) for o in ob if np.hypot(o['x']-x1,o['y']-y1)<8/PX]
    cand=[]
    for x,y,f in near:
        s=sky(x,y); cand.append((round((s[0]-ra0)*cd*3600,2),round((s[1]-dec0)*3600,2),round(x,1),round(y,1),round(f)))
    print(f'\n== {chip} {band} stars {len(T)} shift {sh.round(1)} guess {x1:.1f} {y1:.1f} fwhm {fw}'); print('  sources near (dRA,dDec arcsec,x,y,flux):',cand)
    pick=EDGE.get(chip)
    if pick: x,y=pick
    else:
        c=[c for c in cand if np.hypot(c[0],c[1])<3]
        if not c: print('  NO SOURCE'); return None,dict(img=img,x=x1,y=y1,chip=chip)
        c=min(c,key=lambda c:np.hypot(c[0],c[1])); x,y=c[2],c[3]
    q=fit(img,var,bad,P,x,y,R); x,y,f=q[:3]; wx,wy=wincen(img,x,y,sig)
    # blank places
    err=[];bl=[];mo=[];tries=0
    mask=seg>0
    from scipy.ndimage import binary_dilation
    mask=binary_dilation((mask) if edge else (mask|bad),iterations=int(R)+1)
    while len(bl)<nplant and tries<20000:
        tries+=1; X=x+rng.uniform(-.5,.5) if edge else rng.uniform(max(30,x-700),min(nx-30,x+700)); Y=rng.uniform(30,ny-30) if edge else rng.uniform(max(30,y-700),min(ny-30,y+700))
        if mask[int(round(Y)),int(round(X))]: continue
        b0=fit(img,var,bad,P,X,Y,R,free=False); 
        if b0 is None: continue
        XX,YY=int(round(X)),int(round(Y)); s=np.s_[YY-14:YY+15,XX-14:XX+15]
        yy,xx=np.mgrid[YY-14:YY+15,XX-14:XX+15]
        if yy.min()<0 or xx.min()<0 or yy.max()>=ny or xx.max()>=nx: continue
        sv=img[s].copy(),var[s].copy(); st=f*P.at(yy.astype(float),xx.astype(float),Y,X)
        img[s]=sv[0]+st+rng.normal(size=st.shape)*np.sqrt(np.clip(st,0,None)/gain); var[s]=sv[1]+np.clip(st,0,None)/gain
        q2=fit(img,var,bad,P,X+rng.normal()*.3,Y+rng.normal()*.3,R); mm=moments(img,X,Y,sig)
        ww=wincen(img,X,Y,sig); img[s],var[s]=sv
        bl.append(b0[2]); mo.append(mm)
        if q2: err.append((q2[0]-X,q2[1]-Y,ww[0]-X,ww[1]-Y,q2[2]/f))
    err=np.array(err);mo=np.array(mo); rs=lambda v:1.4826*np.nanmedian(abs(v-np.nanmedian(v)))
    sn=f/rs(np.array(bl)); ex,ey=rs(err[:,0]),rs(err[:,1])
    r_,d_,te=sky(x,y); J=np.array([np.subtract(sky(x+1,y)[:2],(r_,d_)),np.subtract(sky(x,y+1)[:2],(r_,d_))])*3600*[np.cos(np.radians(d_)),1]
    cenr,cend=np.hypot(J[0]*ex,J[1]*ey)
    bright=ok&(ce<0.012); 
    floor=[float(np.sqrt(max(rs(loo[a][bright])**2-np.median(ce[bright])**2-np.median(ge[a][ii][bright])**2,0.004**2))) for a in (0,1)] if bright.sum()>8 else [rs(loo[0][ok]),rs(loo[1][ok])]
    tot=[float(np.sqrt(cenr**2+te[0]**2+floor[0]**2)),float(np.sqrt(cend**2+te[1]**2+floor[1]**2))]
    # checks
    skyw,okw,*_=solve(T[:,6],T[:,7],order); rw=skyw(wx,wy)
    sk1=solve(T[:,1],T[:,2],1)[0](x,y); sk3=solve(T[:,1],T[:,2],3)[0](x,y) if len(T)>=40 else None
    off=lambda s:[round((s[0]-r_)*np.cos(np.radians(d_))*3600,3),round((s[1]-d_)*3600,3)]
    mg=m[ii]; fa_=ok&(mg>17)&(mg<20.5); fs=[round(float(np.median(loo[a][fa_])),4) for a in (0,1)]
    f2=ok&(mg>19); f2s=[round(float(np.median(loo[a][f2])),4) for a in (0,1)] if f2.sum() else None
    col=G['bp_rp'][ii]; cg=ok&np.isfinite(col); cs=[np.polyfit(col[cg],res[a][cg],1,w=1/np.hypot(ce[cg],.012)) for a in (0,1)]
    co=[round(float(np.polyval(c,0.95)),4) for c in cs]
    mz=np.median((mg+2.5*np.log10(T[:,3]))[ok])
    mst=np.median(np.array([moments(img,a_,b_,sig) for a_,b_ in T[ok&(T[:,5]>40)][:,1:3]]),0); mt=moments(img,x,y,sig)
    X,Y=int(round(x)),int(round(y)); fy,fx=np.where(dq[max(0,Y-5):Y+6,max(0,X-5):X+6]>0); fy=fy+max(0,Y-5);fx=fx+max(0,X-5)
    fl_=sorted([(round(float(np.hypot(a_-x,b_-y)),1),int(dq[b_,a_])) for a_,b_ in zip(fx,fy) if np.hypot(a_-x,b_-y)<=4])
    # nearest other source: residual image after removing the fitted star, then the detection list
    nb=sorted([(round(float(np.hypot(a_-x,b_-y)*PX),2),round(f_/f,3)) for a_,b_,f_ in near if np.hypot(a_-x,b_-y)>2.5 and np.hypot(a_-x,b_-y)*PX<3])
    H=13; yy,xx=np.mgrid[Y-H:Y+H+1,X-H:X+H+1]; rsd=np.zeros((2*H+1,)*2); in_=(yy>=0)&(xx>=0)&(yy<ny)&(xx<nx)
    rsd[in_]=(img[yy.clip(0,ny-1),xx.clip(0,nx-1)]-f*P.at(yy.astype(float),xx.astype(float),y,x))[in_]
    from scipy.ndimage import correlate
    ms_=correlate(rsd,P.a[HW-6:HW+7,HW-6:HW+7])/(P.a**2).sum(); rr=np.hypot(yy-y,xx-x)*PX; ms_[rr>3]=-1e9; k=np.unravel_index(np.argmax(ms_),ms_.shape)
    resid=dict(dist_arcsec=round(float(rr[k]),2),rel_flux=round(float(ms_[k]/f),3),sn=round(float(ms_[k]/rs(np.array(bl))),1))
    o=dict(image=image,chip=chip,band=band,utc_mid=mid.isot,ra_deg=round(r_,7),dec_deg=round(d_,7),rms_ra=round(tot[0],4),rms_dec=round(tot[1],4),
      err_parts=dict(centroid=[round(float(cenr),4),round(float(cend),4)],star_tie=[round(float(v),4) for v in te],small_scale_floor=[round(float(v),4) for v in floor]),
      sn=round(float(sn),1),x=round(float(x),3),y=round(float(y),3),cen_err_px=[round(float(ex),3),round(float(ey),3)],n_gaia=int(ok.sum()),
      gaia_rms_ra=round(float(res[0][ok].std()),4),gaia_rms_dec=round(float(res[1][ok].std()),4),
      width_ratio=round(float(mt[0]/mst[0]),3),width_ratio_scatter=round(float(rs(mo[:,0])/mst[0]),3),axis_ratio=round(float(mt[1]),3),axis_ratio_stars=round(float(mst[1]),3),axis_ratio_planted=[round(float(v),3) for v in np.percentile(mo[:,1],[5,50,95])],
      flags=[dict(dist_px=a_,code=b_) for a_,b_ in fl_],edge_px=round(float(min(x,y,nx0-1-x,ny-1-y)),1),
      neighbour=dict(detected_within_3as=[dict(dist_arcsec=a_,rel_flux=b_) for a_,b_ in nb],strongest_residual=resid),
      mag_gaiaG_like=round(float(mz-2.5*np.log10(f)),2),chi2=round(float(q[3]),2),n_planted=len(err),
      checks=dict(tie_order=order,planted_bias_px=[round(float(np.median(err[:,k])),3) for k in (0,1)],gaia_17_20p5=dict(n=int(fa_.sum()),median_ra=fs[0],median_dec=fs[1]),gaia_fainter_19=dict(n=int(f2.sum()),median=f2s),
        windowed_minus_fit=off(rw),affine_minus_adopted=off(sk1),cubic_minus_adopted=off(sk3) if sk3 else None,colour_shift_at_bprp0p95=co,openshut_minus_dateobs_s=round(opn,3),mjdend_minus_dateobs_minus_exptime_s=round(end-exp,3)),note='')
    print(json.dumps(o)); return o,dict(img=img,x=x,y=y,chip=chip)
PICK={}
if __name__=='__main__':
    sel=sys.argv[1:]; allp=[]
    old={p['chip']:p for p in json.load(open(OUT))['positions']} if os.path.exists(OUT) else {}
    cut={}
    for l in LIST.splitlines():
        c=l.split()[1]
        if sel and c not in sel: continue
        try: o,im=run(l)
        except Exception as e:
            import traceback; traceback.print_exc(); continue
        X,Y=int(round(im['x'])),int(round(im['y'])); pad=np.pad(im['img'],40); cut[c]=pad[Y:Y+81,X:X+81]
        if o: old[c]=o
        order=[l.split()[1] for l in LIST.splitlines()]
        json.dump(dict(object='A19',method='Empirical star shape (median stack of chip stars, spline shifted) fitted by least squares; Gaia DR3 tie = header TPV + weighted polynomial; errors from planted stars. x,y 0-based. Independent of the first code.',positions=[old[c] for c in order if c in old]),open(OUT,'w'),indent=1)
    np.savez(S+'/second/A19_cut.npz',**cut)
