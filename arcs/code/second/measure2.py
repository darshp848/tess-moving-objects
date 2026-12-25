#!/usr/bin/env python3
"""Independent point-source measurer. usage: measure2.py list.json out.json [id ...]
Entry: {id, chip, files:[image(,dq)(,iv)], place:[RA,Dec]}. dq/iv optional (recognised by _dq/_iv in the name).
Other cameras: scale comes from the header map; without iv the noise comes from the image."""
import os
os.environ.setdefault('OMP_NUM_THREADS','1')
import glob,sys,json,warnings,time,urllib.request,urllib.parse,io,re
import numpy as np, sep
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time,TimeDelta
from astropy.coordinates import get_body_barycentric
from astropy.table import Table
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter,map_coordinates,binary_dilation,median_filter
from scipy.spatial import cKDTree
warnings.filterwarnings('ignore')
sep.set_extract_pixstack(2000000)
HERE=os.path.dirname(os.path.abspath(__file__)); D=np.pi/180
mad=lambda a:1.4826*np.median(np.abs(a-np.median(a)))

def gaia(ra,dec,rad):
    f=f'{HERE}/gaia/g_{ra:.3f}_{dec:.3f}_{rad:.3f}.csv'
    for o in glob.glob(f'{HERE}/gaia/g_*.csv'):   # a cached larger circle will do
        a,b,r=map(float,os.path.basename(o)[2:-4].split('_'))
        if np.hypot((a-ra)*np.cos(dec*D),b-dec)+rad<=r+.012: f=o; break
    if not os.path.exists(f):
        q=("SELECT source_id,ra,dec,ra_error,dec_error,pmra,pmdec,pmra_error,pmdec_error,parallax,ruwe,phot_g_mean_mag,bp_rp FROM gaia_dr3.gaia_source "
           f"WHERE 't'=q3c_radial_query(ra,dec,{ra:.5f},{dec:.5f},{rad:.4f})")
        data=urllib.parse.urlencode(dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',MAXREC=200000,QUERY=q)).encode()
        for k in range(5):
            try:
                r=urllib.request.urlopen(urllib.request.Request('https://datalab.noirlab.edu/tap/sync',data,{'User-Agent':'python-client'}),timeout=60).read()
                if r[:9]!=b'source_id': raise IOError(r[:80])
                open(f,'wb').write(r); break
            except Exception as e:
                if k==4: raise
                time.sleep(30*2**k)
    t=Table.read(f,format='csv')
    g={c:np.ma.filled(np.ma.asarray(t[c],float),np.nan) for c in t.colnames if c!='source_id'}
    g['ref_epoch']=2016.0  # Gaia DR3 epoch; this copy has no epoch column
    return g

def gaia_at(g,t):
    dt=t.jyear-g['ref_epoch']; z=lambda a:np.where(np.isfinite(a),a,0.)
    e=get_body_barycentric('earth',t).xyz.to_value('au'); a,d=g['ra']*D,g['dec']*D
    plx=z(g['parallax'])
    dra=z(g['pmra'])*dt+plx*(e[0]*np.sin(a)-e[1]*np.cos(a))
    dde=z(g['pmdec'])*dt+plx*(e[0]*np.cos(a)*np.sin(d)+e[1]*np.sin(a)*np.sin(d)-e[2]*np.cos(d))
    return g['ra']+dra/3.6e6/np.cos(d),g['dec']+dde/3.6e6

class Img:
    def __init__(s,e):
        s.id=e['id']; s.e=e
        fi=[f for f in e['files'] if not re.search(r'_(dq|iv)\.fits',f)][0]
        dq=[f for f in e['files'] if '_dq.fits' in f]; iv=[f for f in e['files'] if '_iv.fits' in f]
        def first(f):
            hs=[h for h in fits.open(f) if h.data is not None and h.data.ndim==2]
            return next((h for h in hs if h.name.lower()==str(e.get('chip')).lower()),hs[0])
        H=fits.open(fi); h=first(fi); s.d=h.data.astype('f4').copy(order='C'); s.hdr=h.header
        s.q=lambda k,o=None:h.header.get(k,H[0].header.get(k,o))
        s.ny,s.nx=s.d.shape; s.w=WCS(h.header)
        s.dq=first(dq[0]).data.astype(int) if dq else np.zeros(s.d.shape,int)
        s.bits=str(s.q('PLVER','')).startswith(('V1','V2','V3'))
        bad=(s.dq!=0)|~np.isfinite(s.d)
        if not dq:   # no mask: dead (zero) pixels and saturation from the header
            s.dq[s.d==0]=1; s.dq[s.d>=.95*float(s.q('SATURATE',65000) or 65000)]=3; s.dq[:,np.median(s.d,0)==0]=1; bad|=s.dq!=0
        s.d[~np.isfinite(s.d)]=0
        if iv:
            v=first(iv[0]).data.astype('f4'); b0=(v.shape[0]-s.ny)//2; b1=(v.shape[1]-s.nx)//2; v=v[b0:b0+s.ny,b1:b1+s.nx]   # some files keep a border
            bad|=~(v>0)
        d0=s.q('DATE-OBS'); 
        if 'T' not in d0: d0=d0+'T'+str(s.q('UTC-OBS',s.q('UT'))).rjust(11,'0')
        s.exp=float(s.q('EXPTIME')); s.t=Time(d0,scale='utc')+TimeDelta(s.exp/2,format='sec')
        so,sc_=s.q('SHUTOPEN'),s.q('SHUTCLOS')
        if isinstance(so,str) and isinstance(sc_,str) and ':' in so and ':' in sc_:
            z=[Time(q if 'T' in q else d0[:11]+q,scale='utc') for q in (so,sc_)]; s.t=z[0]+(z[1]-z[0])/2
        b=sep.Background(s.d,mask=bad,bw=64,bh=64,fw=3,fh=3); s.sub=s.d-b.back(); rms=b.rms()
        s.bad=bad; s.rms=rms
        s.gain=float(s.q('GAIN',s.q('GAINA',1.5)) or 1.5)
        # noise: measured sky scatter plus source photons
        s.var=rms**2
        c=s.w.all_pix2world([[s.nx/2,s.ny/2]],0)[0]; s.cen=c
        s.sc=np.sqrt(abs(np.linalg.det(s.w.pixel_scale_matrix)))*3600
        s.cat,s.seg=sep.extract(s.sub,1.5,err=rms,mask=bad,minarea=5,segmentation_map=True,deblend_cont=0.005)
        s.R=None
    def world(s,x,y): return s.w.all_pix2world(np.atleast_1d(x),np.atleast_1d(y),0)
    def pix(s,ra,dec):
        try: X,Y=s.w.all_world2pix(np.atleast_1d(ra),np.atleast_1d(dec),0,maxiter=40,tolerance=1e-5,quiet=True)
        except Exception: X=Y=np.full(np.size(ra),np.nan)
        return X,Y
    # ---- star shape: rotated Moffat times flux, plus tabulated residual
    def moff(s,dx,dy,p):
        a,b,th,be=p; c,n=np.cos(th),np.sin(th); u=(dx*c+dy*n)/a; v=(-dx*n+dy*c)/b
        return (be-1)/(np.pi*a*b)*(1+u*u+v*v)**-be
    def P(s,dx,dy,scale=1.):
        m=s.moff(dx/scale,dy/scale,s.psf)
        if s.res is not None:
            m=m+map_coordinates(s.res,[dy/scale/.5+s.rc,dx/scale/.5+s.rc],order=1,cval=0)
        return m/scale**2
    def cut(s,x,y,R,img=None,keep=False):
        ix,iy=int(round(x)),int(round(y))
        y0,y1,x0,x1=max(iy-R,0),min(iy+R+1,s.ny),max(ix-R,0),min(ix+R+1,s.nx)
        Y,X=np.mgrid[y0:y1,x0:x1]; k=(X-ix)**2+(Y-iy)**2<=R*R+.5
        if not keep: k&=~s.bad[y0:y1,x0:x1]
        im=s.sub if img is None else img
        return X[k].astype(float),Y[k].astype(float),im[y0:y1,x0:x1][k].astype(float),s.var[y0:y1,x0:x1][k].astype(float)
    def starfit(s,x,y,free=False,p0=None):
        X,Y,I,V=s.cut(x,y,s.R)
        if len(I)<0.9*(s.foot.sum() if hasattr(s,'foot') else np.pi*s.R**2): return None
        W=1/np.sqrt(V+np.maximum(I,0)/s.gain+(0.02*np.maximum(I,0))**2)
        f0=max(I.sum(),1.)
        if free:
            fn=lambda q:(q[0]*f0*s.moff(X-q[1],Y-q[2],[abs(q[3]),abs(q[4]),q[5],abs(q[6])+1.05])+q[7]*np.sqrt(V[0])-I)*W
            q=[1,x,y,p0,p0*.95,.3,2,0]
        else:
            fn=lambda q:(q[0]*f0*s.P(X-q[1],Y-q[2])+q[3]*np.sqrt(V[0])-I)*W
            q=[1,x,y,0]
        r=least_squares(fn,q,method='lm',max_nfev=400)
        return r.x,f0,2*r.cost/len(I)
    def prepare(s):
        s.R=6; s.res=None; c=s.cat
        g=gaia(s.cen[0],s.cen[1],np.hypot(s.nx,s.ny)/2*s.sc/3600+.01); ra,de=gaia_at(g,s.t)
        X,Y=s.pix(ra,de); s.gx,s.gy=X,Y
        ok=(X>25)&(Y>25)&(X<s.nx-25)&(Y<s.ny-25)
        # coarse shift between header map and stars
        T=cKDTree(np.c_[c['x'],c['y']]); br=c['flux']>np.percentile(c['flux'],50); T=cKDTree(np.c_[c['x'],c['y']][br])
        st=np.c_[X,Y][ok]; pr=[(T.data[j]-p) for p in st for j in T.query_ball_point(p,12/s.sc)]; pr=np.array(pr)
        n=[len(z) for z in cKDTree(pr).query_ball_point(pr,3)]; sh=np.median(pr[cKDTree(pr).query_ball_point(pr[np.argmax(n)],3)],0); s.shift=sh
        TA=cKDTree(np.c_[c['x'],c['y']]); dd,ii=TA.query(np.c_[X,Y]+sh)
        ok&=(dd<4)&(g['phot_g_mean_mag']>15)
        idx=np.where(ok)[0]; iso=TA.query(np.c_[c['x'],c['y']][ii[idx]],k=2)[0][:,1]>3/s.sc; idx=idx[iso]
        o=c[ii[idx]]; pk=o['cpeak']/s.rms[o['y'].astype(int),o['x'].astype(int)]
        fw=np.median(2*np.sqrt(np.log(2)*(o['a']**2+o['b']**2)))
        s.R=int(np.ceil(max(6,1.8*fw)))
        good=(pk>8)&(o['flag']==0); idx,o,pk=idx[good],o[good],pk[good]
        # free fits on the best stars near the place
        px,py=s.pix(*s.e['place']); s.px,s.py=float(px[0]),float(py[0])
        cand=np.where((pk>40))[0]; cand=cand[np.argsort(np.hypot(o['x'][cand]-s.px,o['y'][cand]-s.py))][:60]
        if len(cand)<10: cand=np.argsort(-pk)[:20]
        ps=[]
        for j in cand:
            r=s.starfit(o['x'][j],o['y'][j],True,fw/1.3)
            if r is None: continue
            q=r[0]; a,b,th,be=abs(q[3]),abs(q[4]),q[5],abs(q[6])+1.05
            F=2*np.sqrt(2**(1/be)-1); ps.append((a*F,b*F,th,be,q[1],q[2],q[0]*r[1],q[7]*s.rms[int(q[2]),int(q[1])],r[2]))
        ps=np.array(ps); be=np.clip(np.median(ps[:,3]),1.8,6)
        # average second-moment style matrix
        c_,n_=np.cos(ps[:,2]),np.sin(ps[:,2]); A,B=ps[:,0]**2,ps[:,1]**2
        M=np.array([[np.median(A*c_**2+B*n_**2),np.median((A-B)*c_*n_)],[0,np.median(A*n_**2+B*c_**2)]]); M[1,0]=M[0,1]
        ev,U=np.linalg.eigh(M); F=2*np.sqrt(2**(1/be)-1); a,b=np.sqrt(ev[::-1])/F; s.psf=[a,b,np.arctan2(U[1,1],U[0,1]),be]
        size=np.sqrt(ps[:,0]*ps[:,1]); keep=abs(size/np.median(size)-1)<.12
        s.fwhm=float(np.sqrt(a*b)*F); s.npsf=int(keep.sum()); s.psf_ratio=float(a/b); s.beta=float(be)
        s.R=int(np.ceil(max(6,1.8*s.fwhm)))
        s.rc=2*s.R+2; ng=2*s.rc+1
        for it in range(2):   # residual table
            acc=[]
            for q in ps[keep]:
                r=s.starfit(q[4],q[5]); 
                if r is None: continue
                f=r[0][0]*r[1]; x,y=r[0][1:3]; X1,Y1,I,V=s.cut(x,y,s.R); acc.append(np.c_[X1-x,Y1-y,(I-r[0][3]*np.sqrt(V[0]))/f-s.P(X1-x,Y1-y)])
            acc=np.vstack(acc); gx=np.round(acc[:,0]/.5).astype(int)+s.rc; gy=np.round(acc[:,1]/.5).astype(int)+s.rc
            k=(gx>=0)&(gx<ng)&(gy>=0)&(gy<ng); key=gy[k]*ng+gx[k]; v=acc[k,2]; od=np.argsort(key); key,v=key[od],v[od]
            u,st0=np.unique(key,return_index=True); tab=np.zeros(ng*ng)
            for kk,vv in zip(u,np.split(v,st0[1:])): 
                if len(vv)>=4: tab[kk]=np.median(vv)
            tab=gaussian_filter(tab.reshape(ng,ng),.8); s.res=tab if s.res is None else s.res+tab
        # tie: all good stars
        rows=[]
        for j in range(len(o)):
            if g['ruwe'][idx[j]]>1.4 or not np.isfinite(g['pmra'][idx[j]]): continue
            r=s.starfit(o['x'][j],o['y'][j])
            if r is None or abs(r[0][1]-o['x'][j])>2 or r[0][0]<=0: continue
            rows.append((r[0][1],r[0][2],ra[idx[j]],de[idx[j]],r[0][0]*r[1],g['phot_g_mean_mag'][idx[j]],g['bp_rp'][idx[j]]))
        s.st=np.array(rows); s.finish()
    def finish(s):
        S=s.st; w=s.world(S[:,0],S[:,1])
        dx=(S[:,2]-w[0])*np.cos(S[:,3]*D)*3600; dy=(S[:,3]-w[1])*3600
        sig=np.hypot(.012,np.sqrt(S[:,4]/s.gain+np.pi*s.fwhm**2*np.median(s.rms)**2)/S[:,4]*s.fwhm*.5*s.sc)
        def poly(order):
            A=s.A(S[:,0],S[:,1],order); k=(abs(dx-np.median(dx))<.6)&(abs(dy-np.median(dy))<.6)
            for _ in range(12):
                W=1/sig[k,None]; cx=np.linalg.lstsq(A[k]*W,dx[k]*W[:,0],rcond=None)[0]; cy=np.linalg.lstsq(A[k]*W,dy[k]*W[:,0],rcond=None)[0]
                rx,ry=dx-A@cx,dy-A@cy; k2=(abs(rx)<np.maximum(3.5*mad(rx[k]),.02)*np.maximum(1,sig/.05))&(abs(ry)<np.maximum(3.5*mad(ry[k]),.02)*np.maximum(1,sig/.05))
                if (k2==k).all(): break
                k=k2
            chi=np.sqrt(max(1,np.sum((rx[k]**2+ry[k]**2)/sig[k]**2)/(2*k.sum()-2*A.shape[1])))
            C=np.linalg.inv((A[k]/sig[k,None]**2).T@A[k])*chi**2
            return dict(o=order,cx=cx,cy=cy,C=C,n=int(k.sum()),sx=float(np.std(rx[k])),sy=float(np.std(ry[k])),chi=float(chi))
        s.tie1=poly(1); s.tie=poly(2) if len(S)>=30 else s.tie1
        if 14<=len(S)<30:   # few stars: quadratic only if it clearly fits better
            t2=poly(2)
            if t2['n']>=max(12,s.tie1['n']-2) and t2['chi']<.6*s.tie1['chi']: s.tie=t2
        # zero point (AB-like, from Gaia colours; z is rougher)
        x=S[:,6]; G=S[:,5]; band=str(s.q('FILTER','r')).strip()[0]
        gg=G-(.2199-.6365*x-.1548*x**2+.0064*x**3); rr=G-(-.09837+.08592*x+.1907*x**2-.1701*x**3+.02263*x**4); i=G-(-.293+.6404*x-.09609*x**2-.002104*x**3)
        m=dict(g=gg,r=rr,i=i,z=i-(.55*(rr-i)-.02)).get(band,G); k=(x>.5)&(x<1.8)
        zz=(m+2.5*np.log10(S[:,4]))[k]; s.zp=float(np.median(zz)); s.zps=float(mad(zz)); s.band=band
        # blank places
        s.big=binary_dilation(s.seg>0,iterations=1)
    def A(s,x,y,o):
        u=(np.atleast_1d(x)-s.nx/2)/s.nx*2; v=(np.atleast_1d(y)-s.ny/2)/s.ny*2
        return np.stack([u**a*v**b for a in range(o+1) for b in range(o+1-a)],1)
    def sky(s,x,y,t=None):
        t=t or s.tie; ra,de=s.world(x,y); A=s.A(x,y,t['o']); de2=de+A@t['cy']/3600
        return float((ra+A@t['cx']/3600/np.cos(de*D))[0]),float(de2[0]),float(np.sqrt((A@t['C']@A.T)[0,0]))
    def lin(s,x,y,img=None,cx=None,cy=None,keep=False):
        """flux and formal error at fixed place, local sky level free"""
        X,Y,I,V=s.cut(x if cx is None else cx,y if cy is None else cy,s.R,img,keep)
        if len(I)<30: return np.nan,np.nan
        p=s.P(X-x,Y-y); W=1/V
        a,b,c=(p*p*W).sum(),(p*W).sum(),W.sum(); d=a*c-b*b
        if (p.sum()<.5) or d<=0: return np.nan,np.nan
        return ((I*p*W).sum()*c-(I*W).sum()*b)/d,np.sqrt(c/d)
    def blanks(s,x0,y0,rad,n,seed=1):
        rng=np.random.default_rng(seed); out=[]; m=s.R+2; tr=cKDTree(np.c_[s.cat['x'],s.cat['y']]); lim=np.median(s.rms)*5
        for _ in range(60000):
            x,y=x0+rng.uniform(-rad,rad),y0+rng.uniform(-rad,rad)
            if not(m<x<s.nx-m and m<y<s.ny-m) or np.hypot(x-x0,y-y0)<2*s.R+4: continue
            ix,iy=int(round(x)),int(round(y))
            if s.bad[iy-s.R:iy+s.R+1,ix-s.R:ix+s.R+1].any(): continue
            js=tr.query_ball_point([x,y],s.R+3)
            if len(js) and (s.cat['flux'][js]>6*np.median(s.rms)*s.fwhm*1.5).any(): continue
            out.append((x,y))
            if len(out)==n: break
        return np.array(out)
    def nl(s,x,y,img=None,shape=False,keep=False):
        """free centre (and, if shape, free widths) fit"""
        X,Y,I,V=s.cut(x,y,s.R,img,keep); f0,_=s.lin(x,y,img,keep=keep); f0=max(f0,s.sigf); W=1/np.sqrt(V); sg=np.sqrt(np.median(V))
        if not shape:
            r=least_squares(lambda q:(q[0]*f0*s.P(X-q[1],Y-q[2])+q[3]*sg-I)*W,[1,x,y,0],method='lm',max_nfev=200)
            return r.x[1],r.x[2],r.x[0]*f0,2*r.cost/max(1,len(I)-4)
        a,b,th,be=s.psf; F=1
        # covariance-like form keeps the ellipse well behaved
        def mod(q):
            l,e1,e2=np.exp(np.clip(q[4],-2,2)),np.tanh(q[5]),np.tanh(q[6]); e=min(np.hypot(e1,e2),.95)
            sz=np.sqrt(a*b)*l; k=np.sqrt((1+e)/(1-e)); return q[0]*f0*s.moff(X-q[1],Y-q[2],[sz*np.sqrt(k),sz/np.sqrt(k),.5*np.arctan2(e2,e1),be])
        r=least_squares(lambda q:(mod(q)+q[3]*sg-I)*W,[1,x,y,0,0,.01,.01],method='lm',max_nfev=400); q=r.x
        e=min(np.hypot(np.tanh(q[5]),np.tanh(q[6])),.95); return float(np.exp(np.clip(q[4],-2,2))),float(np.sqrt(((1+e)/(1-e))))**1
    def scan(s,x0,y0,rad,img=None,keep=False):
        """all peaks of flux/scatter within rad pixels"""
        n=int(np.ceil(rad))+1; M=np.full((2*n+1,2*n+1),np.nan)
        for j in range(-n,n+1):
            for i in range(-n,n+1):
                x,y=x0+i,y0+j
                if 0<=x<s.nx and 0<=y<s.ny: M[j+n,i+n]=s.lin(x,y,img,keep=keep)[0]/s.sigf
        out=[]; Z=np.where(np.isfinite(M),M,-99)
        for j in range(1,2*n):
            for i in range(1,2*n):
                if Z[j,i]>=Z[j-1:j+2,i-1:i+2].max() and Z[j,i]>2.5:
                    x,y,f,c=s.nl(x0+i-n,y0+j-n,img,keep=keep)
                    if np.hypot(x-(x0+i-n),y-(y0+j-n))<2.5 and np.hypot(x-x0,y-y0)<=rad:
                        out.append(dict(x=x,y=y,flux=f,sn=s.lin(x,y,img,keep=keep)[0]/s.sigf,chi2=c))
        out.sort(key=lambda o:-o['sn']); u=[]
        for o in out:
            if all(np.hypot(o['x']-v['x'],o['y']-v['y'])>1.5 for v in u): u.append(o)
        return u,Z
    def codes(s,x,y,r=4):
        Y,X=np.mgrid[max(0,int(y)-6):min(s.ny,int(y)+8),max(0,int(x)-6):min(s.nx,int(x)+8)]; k=np.hypot(X-x,Y-y)<=r
        v=s.dq[Y[k],X[k]]; return {int(u):int((v==u).sum()) for u in np.unique(v) if u}

class Remap:
    """header map preceded by an affine map measured on the stars"""
    def __init__(s,w,M): s.w=w; s.M=M; s.I=np.linalg.inv(M[:,:2]); s.pixel_scale_matrix=w.pixel_scale_matrix
    def all_world2pix(s,ra,de,o,**k):
        X,Y=s.w.all_world2pix(ra,de,0,**k); q=s.M@np.vstack([X,Y,np.ones_like(X)]); return q[0],q[1]
    def all_pix2world(s,x,y,o):
        q=s.I@(np.vstack([x,y])-s.M[:,2:]); return s.w.all_pix2world(q[0],q[1],0)
class TImg(Img):
    """trailed stars: the star shape is a table made only from the stars; stars and source use the same table"""
    def P(s,dx,dy,scale=1.):
        return map_coordinates(s.T,[dy/scale/.5+s.rc,dx/scale/.5+s.rc],order=1,cval=0)/scale**2
    def cut(s,x,y,R,img=None,keep=False):
        ix,iy=int(round(x)),int(round(y))
        y0,y1,x0,x1=max(iy-R,0),min(iy+R+1,s.ny),max(ix-R,0),min(ix+R+1,s.nx)
        if y1<=y0 or x1<=x0: return (np.zeros(0),)*4
        Y,X=np.mgrid[y0:y1,x0:x1]; k=s.foot[Y-iy+R,X-ix+R].copy()
        if not keep: k&=~s.bad[y0:y1,x0:x1]
        im=s.sub if img is None else img
        return X[k].astype(float),Y[k].astype(float),im[y0:y1,x0:x1][k].astype(float),s.var[y0:y1,x0:x1][k].astype(float)
    def nl(s,x,y,img=None,shape=False,keep=False):
        if not shape: return Img.nl(s,x,y,img,False,keep)
        X,Y,I,V=s.cut(x,y,s.R,img,keep); f=max(s.lin(x,y,img,keep=keep)[0],s.sigf); sg=np.sqrt(np.median(V))
        r=least_squares(lambda q:(q[0]*f*s.P(X-q[1],Y-q[2],np.exp(np.clip(q[4],-1.5,1.5)))+q[3]*sg-I)/np.sqrt(V),[1,x,y,0,0],method='lm',max_nfev=300)
        return float(np.exp(np.clip(r.x[4],-1.5,1.5))),float('nan')
    def prepare(s):
        s.R=26; n=2*s.R+1; s.foot=np.ones((n,n),bool); s.rc=2*s.R+2; ng=2*s.rc+1; g=gaia(s.cen[0],s.cen[1],np.hypot(s.nx,s.ny)/2*s.sc/3600+.02)
        ra,de=gaia_at(g,s.t); G=g['phot_g_mean_mag']; X,Y=s.pix(ra,de)
        c,_=sep.extract(s.sub,5,err=s.rms,mask=s.bad,minarea=30,segmentation_map=True); r=c['a']/c['b']; m0=r[np.argsort(-c['flux'])[:60]]
        c=c[(r>.55*np.median(m0))&(c['x']>30)&(c['y']>30)&(c['x']<s.nx-30)&(c['y']<s.ny-30)]; th=np.median(c['theta'][np.argsort(-c['flux'])][:60]); c=c[abs(c['theta']-th)<.25]
        c=c[np.argsort(-c['flux'])]; T=cKDTree(np.c_[c['x'],c['y']]); k=(X>-400)&(Y>-400)&(X<s.nx+400)&(Y<s.ny+400)&(G<20.3)&(G>14); st=np.c_[X,Y][k]
        # vote over a turn about the chip centre and a shift, scale held at 1
        c0=np.array([s.nx/2,s.ny/2]); best=(0,)
        # linear parts tried: pure turns, and the field-corner distortion of this chip (first found on 1534608p, 35 stars)
        for t,Q in [(t,np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]])) for t in np.linspace(-2,2,81)*D]+[(99.,np.array([[1.015,-.012],[-.0025,1.012]]))]:
            s2=(st-c0)@Q.T+c0
            pr=np.array([T.data[j]-p for p in s2 for j in T.query_ball_point(p,350)]); K=cKDTree(pr); q=np.array([len(z) for z in K.query_ball_point(pr,5)]); b=int(np.argmax(q))
            if q[b]>best[0]: far=np.hypot(*(pr-pr[b]).T)>25; best=(int(q[b]),t,np.median(pr[K.query_ball_point(pr[b],5)],0),int(q[far].max()),Q)
        n0,t,sh,nx_,Q=best; s.match=dict(turn_deg=float(t/D),shift=sh.tolist(),votes=n0,next_best_votes=nx_)
        M=np.c_[Q,c0-Q@c0+sh]; A3=np.c_[X,Y,np.ones(len(X))]
        for tol,aff in ((8,1),(6,1),(5,1),(5,1),(4,1),(3,1),(3,1)):
            p=A3@M.T; d,j=T.query(p); ok=(d<tol)&(G<20.8); P0=np.c_[X,Y][ok]; P1=T.data[j[ok]]
            if aff: M=np.linalg.lstsq(A3[ok],P1,rcond=None)[0].T
            else:
                a,b=P0.mean(0),P1.mean(0); H=(P0-a).T@(P1-b); U,_,V=np.linalg.svd(H); Q=(U@V).T; M=np.c_[Q,b-Q@a]
        s.match['rms_px']=float(np.sqrt(np.mean(np.sum((A3[ok]@M.T-P1)**2,1))))
        s.match.update(n=int(ok.sum()),affine=M.tolist()); s.w=Remap(s.w,M); X,Y=s.pix(ra,de); s.gx,s.gy=X,Y; s.shift=np.zeros(2)
        d,j=T.query(np.c_[X,Y]); ok=np.where((d<4)&np.isfinite(d))[0]; xy=T.data[j[ok]].copy(); o=c[j[ok]]
        clean=(o['cpeak']/s.rms[o['y'].astype(int),o['x'].astype(int)]>12)&((o['flag']&~3)==0)   # long trails are often split by the detector; isolation is tested with Gaia below
        # a second Gaia star inside the stamp spoils it
        clean&=np.array([np.sum((np.hypot(X-X[i],Y-Y[i])<34)&(G<G[i]+3))==1 for i in ok])
        gr=(np.arange(ng)-s.rc)*.5; gy_,gx_=np.meshgrid(gr,gr,indexing='ij'); s.T=None
        good=np.where(clean)[0]; cx=xy[good].copy()
        for it in range(6):
            Z=[]
            for a,(x,y) in enumerate(cx):
                ix,iy=int(round(x)),int(round(y)); h=s.R+4
                if ix-h<0 or iy-h<0 or ix+h>=s.nx or iy+h>=s.ny or s.bad[iy-h:iy+h+1,ix-h:ix+h+1].mean()>.02: Z.append(np.full((ng,ng),np.nan)); continue
                st=s.sub[iy-h:iy+h+1,ix-h:ix+h+1].astype(float); bb=s.bad[iy-h:iy+h+1,ix-h:ix+h+1]; st=np.where(bb,median_filter(st,5),st); st=st-np.median(st[(s.foot_far if it else np.hypot(*np.mgrid[-h:h+1,-h:h+1])>s.R-4)])
                z=map_coordinates(st,[gy_+y-iy+h,gx_+x-ix+h],order=3,cval=0); Z.append(z/(z.sum()*.25))
            Z=np.array(Z); keep=np.isfinite(Z[:,0,0])
            if it>1:
                dv=np.array([np.nanstd(z-s.T) for z in Z]); keep&=dv<2.5*np.nanmedian(dv)
            s.T=np.median(Z[keep],0); ext=binary_dilation(gaussian_filter(s.T,1)>.02*s.T.max(),iterations=6); s.T=np.where(ext,s.T,0); s.T/=s.T.sum()*.25
            f=binary_dilation(s.T[2:-2,2:-2][::2,::2]>.05*s.T.max(),iterations=8); s.foot=f[:n,:n]
            h=s.R+4; ff=np.zeros((2*h+1,2*h+1),bool); ff[4:-4,4:-4]=binary_dilation(s.T[2:-2,2:-2][::2,::2]>.03*s.T.max(),iterations=4)[:n,:n]; s.foot_far=~ff
            for a in range(len(cx)):
                r=s.starfit(*cx[a]) if keep[a] else None
                if r is not None and np.hypot(*(r[0][1:3]-cx[a]))<4: cx[a]=r[0][1:3]
        s.npsf=int(keep.sum()); s.psf_ratio=float('nan'); yy,xx=np.nonzero(s.T>.3*s.T.max()); s.trail_len=float(np.hypot(np.ptp(xx),np.ptp(yy))*.5)
        s.fwhm=float(np.median((s.T>.5*s.T.max()).sum(0)[s.T.max(0)>.5*s.T.max()])*.5); s.psf=None; s.res=None
        px,py=s.pix(*s.e['place']); s.px,s.py=float(px[0]),float(py[0]); rows=[]; clip=o['cpeak']/s.rms[o['y'].astype(int),o['x'].astype(int)]>5
        for a in np.where(clip)[0]:
            i=ok[a]
            if g['ruwe'][i]>1.4 or not np.isfinite(g['pmra'][i]) or np.sum((np.hypot(X-X[i],Y-Y[i])<30)&(G<G[i]+2.5))>1: continue
            r=s.starfit(*xy[a])
            if r is None or np.hypot(*(r[0][1:3]-xy[a]))>4 or r[0][0]<=0: continue
            rows.append((r[0][1],r[0][2],ra[i],de[i],r[0][0]*r[1],G[i],g['bp_rp'][i]))
        s.st=np.array(rows); Img.finish(s)

def cr(s,o):
    X,Y,I,V=s.cut(o['x'],o['y'],s.R,keep=True); m=o['flux']*s.P(X-o['x'],Y-o['y']); k=np.hypot(X-o['x'],Y-o['y'])<4
    return float(((I-m)/np.sqrt(V+np.maximum(m,0)/s.gain))[k].max())

def do(a):
    e,allp=a; t0=time.time(); s=(TImg if e.get('trail') or e['id'] in ('1534608p','1534609p','1534610p') else Img)(e); s.prepare(); x0,y0=s.px,s.py
    # rounded place through the tie: correct pixel start by the tie offset
    for _ in range(2):
        r,d,_e=s.sky(x0,y0); X,Y=s.pix(e['place'][0]-(r-e['place'][0]),e['place'][1]-(d-e['place'][1])); 
        x0,y0=s.px+float(X[0])-s.px,s.py+float(Y[0])-s.py; break
    B=s.blanks(x0,y0,700,300); fl=np.array([s.lin(x,y)[0] for x,y in B]); fe=np.array([s.lin(x,y)[1] for x,y in B])
    B=B[np.isfinite(fl)]; fe=fe[np.isfinite(fl)]; fl=fl[np.isfinite(fl)]; k=abs(fl-np.median(fl))<4*mad(fl); s.sigf=float(np.std(fl[k])); B=B[k]   # places on unmasked defects are not blank
    
    mag=lambda f:float(s.zp-2.5*np.log10(f)) if f>0 else None
    out=dict(id=s.id,utc_mid=s.t.isot,jd_mid=s.t.jd,exptime=s.exp,band=s.band,airmass=s.q('AIRMASS'),scale=s.sc,fwhm_arcsec=s.fwhm*s.sc,psf_axis_ratio=s.psf_ratio,n_psf=s.npsf,
        n_tie=s.tie['n'],tie_order=s.tie['o'],tie_rms=[s.tie['sx'],s.tie['sy']],tie_chi=s.tie['chi'],n_blank=len(fl),blank_mean_sigma=float(np.mean(fl[k])/s.sigf),
        blank_over_formal=float(s.sigf/np.nanmedian(fe)),zp=s.zp,zp_scatter=s.zps,mag5=mag(5*s.sigf),flux5=5*s.sigf,plver=s.q('PLVER'),dq_kind='bits' if s.bits else 'codes',place_pix=[x0,y0])
    if hasattr(s,'match'): out['trail_match']=s.match; out['trail_len_px']=s.trail_len
    pk,_=s.scan(x0,y0,6/s.sc)
    pk2,_=s.scan(x0,y0,2.5/s.sc,keep=True)
    def full(o,keep=False):
        x,y=o['x'],o['y']; ra,de,te=s.sky(x,y); r1,d1,_=s.sky(x,y,s.tie1); w,ar=s.nl(x,y,shape=True,keep=keep)
        o=dict(o,ra=round(ra,7),dec=round(de,7),tie_err=te,order1_minus_order2=[(r1-ra)*3600*np.cos(de*D),(d1-de)*3600],mag=mag(o['flux']),width_rel=w,axis_ratio=ar,
            edge_px=float(min(x,y,s.nx-1-x,s.ny-1-y)),mask4=s.codes(x,y),max_pixel_excess_sigma=cr(s,o),off_place=float(np.hypot(x-x0,y-y0)*s.sc))
        # planted copies
        rng=np.random.default_rng(5); q=[]
        for bx,by in B[:200]:
            im=s.sub; X=slice(int(by)-s.R-4,int(by)+s.R+6),slice(int(bx)-s.R-4,int(bx)+s.R+6)
            if X[0].start<0 or X[1].start<0: continue
            YY,XX=np.mgrid[X[0],X[1]]; ok=(YY<s.ny)&(XX<s.nx); YY,XX=YY[ok],XX[ok]; old=im[YY,XX].copy()
            im[YY,XX]+=o['flux']*s.P(XX-bx,YY-by)+rng.normal(size=XX.size)*np.sqrt(np.maximum(o['flux']*s.P(XX-bx,YY-by),0)/s.gain)
            try:
                a=s.nl(bx+rng.uniform(-.7,.7),by+rng.uniform(-.7,.7)); 
                if np.hypot(a[0]-bx,a[1]-by)>s.R: q.append((99,99,0,np.nan,np.nan,np.nan)); continue
                b=s.nl(a[0],a[1],shape=True); q.append((a[0]-bx,a[1]-by,a[2]/o['flux'],b[0],b[1],a[3]))
            finally: im[YY,XX]=old
        q=np.array(q); k=np.hypot(q[:,0],q[:,1])<max(3,s.fwhm*.75)
        # pixel axes -> sky axes
        M=s.w.pixel_scale_matrix*3600; v=(M@(q[k,:2]-0).T); sx,sy=np.std(v[0]),np.std(v[1])
        o.update(n_planted=len(q),planted_lost=int((~k).sum()),cen_err=[float(sx),float(sy)],planted_bias=[float(v[0].mean()),float(v[1].mean())],err=[float(np.hypot(sx,te)),float(np.hypot(sy,te))],
            planted_width_95=[float(z) for z in np.nanpercentile(q[:,3],[2.5,97.5])],planted_axis_95=float(np.nanpercentile(q[:,4],95)),planted_chi2_95=float(np.nanpercentile(q[:,5],95)))
        return o
    inn=[p for p in pk if np.hypot(p['x']-x0,p['y']-y0)*s.sc<=2.5]
    out['sources']=[full(p) for p in inn if p['sn']>=3.5][:3]
    out['best_peak_below']=None if out['sources'] else (dict(sn=inn[0]['sn'],ra=s.sky(inn[0]['x'],inn[0]['y'])[0],dec=s.sky(inn[0]['x'],inn[0]['y'])[1]) if inn else None)
    out['unmasked_peaks']=[dict(sn=p['sn'],sky=s.sky(p['x'],p['y'])[:2],mask4=s.codes(p['x'],p['y'])) for p in pk2 if p['sn']>=3.5]
    for o in out['sources']:
        o['neighbours_3as']=[dict(d=float(np.hypot(p['x']-o['x'],p['y']-o['y'])*s.sc),sn=p['sn'],mag=mag(p['flux'])) for p in pk if .3<np.hypot(p['x']-o['x'],p['y']-o['y'])*s.sc<=3 and p['sn']>=3]
        d=np.hypot(s.gx+s.shift[0]-o['x'],s.gy+s.shift[1]-o['y'])*s.sc; o['nearest_gaia']=float(np.nanmin(d))
    # other places
    out['cross']=[]
    for i,(rp,dp) in allp:
        if i==s.id: continue
        X,Y=s.pix(rp,dp)
        if not(np.isfinite(X[0]) and 0<=X[0]<s.nx and 0<=Y[0]<s.ny): continue
        r,d,_e=s.sky(X[0],Y[0]); X2,Y2=s.pix(2*rp-r,2*dp-d); p,_=s.scan(float(X2[0]),float(Y2[0]),3.5/s.sc)
        out['cross'].append(dict(place_of=i,xy=[float(X2[0]),float(Y2[0])],mask4=s.codes(X2[0],Y2[0]),peaks=[dict(sn=q['sn'],mag=mag(q['flux']),sky=s.sky(q['x'],q['y'])[:2]) for q in p if q['sn']>3]))
    # star-like catalogue for chance counts (S/N>=5)
    if '--cat' in sys.argv:
        c=s.cat; L=[]
        for o in c[(c['flux']>3*s.sigf)|(c['cflux']>3*s.sigf)]:
            x,y=o['x'],o['y']
            if not(s.R<x<s.nx-s.R and s.R<y<s.ny-s.R) or s.codes(x,y): continue
            f=s.lin(x,y)[0]
            if not f>4.5*s.sigf: continue
            u=s.nl(x,y)
            if not np.isfinite(u[:3]).all() or np.hypot(u[0]-x,u[1]-y)>2: continue
            x,y=u[:2]; f=s.lin(x,y)[0] if (0<x<s.nx and 0<y<s.ny) else 0
            if not f>=5*s.sigf: continue
            try: w,ar=s.nl(x,y,shape=True)
            except ValueError: continue
            L.append((*s.sky(x,y)[:2],f/s.sigf,mag(f) or 99,w,ar,x,y))
        np.save(f'{HERE}/cache/{s.id}_cat.npy',np.array(L))
        out['n_cat']=len(L)
    out['sec']=time.time()-t0
    return out

def safe(a):
    try: return do(a)
    except Exception:
        import traceback; return dict(id=a[0]['id'],failed=traceback.format_exc()[-1200:])

if __name__=='__main__':
    from multiprocessing import Pool
    L=json.load(open(sys.argv[1])); ids=[a for a in sys.argv[3:] if not a.startswith('--')]
    allp=[(e['id'],e['place']) for e in L]; todo=[(e,allp) for e in L if not ids or e['id'] in ids]
    R=json.load(open(sys.argv[2])) if os.path.exists(sys.argv[2]) else []
    with Pool(2) as p:
        for r in p.imap_unordered(safe,todo):
            R=[q for q in R if q['id']!=r['id']]+[r]; json.dump(R,open(sys.argv[2],'w'),indent=1)
            if 'failed' in r: print(r['id'],r['failed'],flush=True); continue
            print(r['id'],r['utc_mid'],'%.2f"'%r['fwhm_arcsec'],'tie',r['n_tie'],np.round(r['tie_rms'],3),'m5 %.2f'%r['mag5'],'b/f %.2f'%r['blank_over_formal'],'mean %.2f'%r['blank_mean_sigma'],[(q['ra'],q['dec'],round(q['sn'],1),round(q['width_rel'],2),round(q['axis_ratio'],2),np.round(q['err'],3).tolist(),q['mask4'],round(q['mag'],2)) for q in r['sources']],r['best_peak_below'],'%.0fs'%r['sec'],flush=True)
