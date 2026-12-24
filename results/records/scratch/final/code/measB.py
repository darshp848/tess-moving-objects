"""Code B, written apart from code A. Empirical PSF from bright stars on the CCD, least-squares PSF fit (x, y, flux, sky) with the
inverse-variance image. Stars are found on the image first (sep) and then matched. Plate solution: header TPV distortion kept, robust
(Huber) affine correction in sky coordinates over the whole CCD, colour term in Legacy g-r. Astropy does the Gaia motion (no parallax)."""
import sys,json,io,gzip,numpy as np,sep,warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time; from astropy.coordinates import SkyCoord,search_around_sky; import astropy.units as U
from scipy.ndimage import map_coordinates,spline_filter; from scipy.optimize import least_squares
D='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/final/'; H=12; GR=0.95
def opn(p):
    raw=open(p,'rb').read(); raw=gzip.decompress(raw) if raw[:2]==b'\x1f\x8b' else raw; return fits.open(io.BytesIO(raw))
def fl(v): return float(v) if v not in('','null',None) else np.nan
class Frame:
    def __init__(s,ccd):
        h=opn(D+f'img/im_{ccd}.fits'); s.h0,s.h1=h[0].header,h[-1].header; a=np.ascontiguousarray(h[-1].data.astype('f8')); s.dq=opn(D+f'img/dq_{ccd}.fits')[-1].data!=0; s.iv=opn(D+f'img/iv_{ccd}.fits')[-1].data.astype('f8'); s.iv[s.dq]=0
        s.bad=s.iv<=0; b=sep.Background(a,mask=s.bad,bw=128,bh=128); s.a=a-b.back(); s.w=WCS(s.h1); s.f=s.h1['FWHM']; s.sat=s.h1.get('SATURATE',45000); s.ivm=np.median(s.iv[~s.bad]); s.gain=np.mean([s.h1['GAINA'],s.h1['GAINB']]); s.mid=(s.h0['MJD-OBS']+s.h0['MJD-END'])/2
    def cut(s,x,y,h=H):
        X,Y=int(np.floor(x+.5)),int(np.floor(y+.5)); 
        if X-h<0 or Y-h<0 or X+h+1>s.a.shape[1] or Y+h+1>s.a.shape[0]: 
            p=np.pad; sl=np.s_[max(0,Y-h):Y+h+1,max(0,X-h):X+h+1]; o=np.zeros((2*h+1,2*h+1)); v=o.copy(); yy0,xx0=max(0,h-Y),max(0,h-X); z=s.a[sl]; o[yy0:yy0+z.shape[0],xx0:xx0+z.shape[1]]=z; v[yy0:yy0+z.shape[0],xx0:xx0+z.shape[1]]=s.iv[sl]; return o,v,X,Y
        return s.a[Y-h:Y+h+1,X-h:X+h+1],s.iv[Y-h:Y+h+1,X-h:X+h+1],X,Y
yy,xx=np.mgrid[-H:H+1,-H:H+1].astype(float)
class PSF:
    """image grid model, value at (dx,dy) by cubic spline"""
    def __init__(s,m): s.c=spline_filter(m,order=3); s.m=m
    def at(s,dx,dy): return map_coordinates(s.c,[yy-dy+H,xx-dx+H],order=3,mode='constant',prefilter=False)
def psffit(F,P,x,y,flux0=None,rad=None,free=True):
    d,v,X,Y=F.cut(x,y); rad=rad or 1.6*F.f; rr=np.hypot(xx,yy); g=(rr<rad)&(v>0)
    if g.sum()<30: return None
    # noise: sky plus the source's own photons
    s2=1/np.where(v>0,v,1); f0=max(flux0 or (d*(rr<F.f)).sum(),1.); 
    m0=np.clip(P.at(x-X,y-Y),0,None)*f0; e=np.sqrt(s2+m0/F.gain+(0.01*m0)**2)
    def r(p): return ((P.at(p[0],p[1])*p[2]*f0+p[3]*np.sqrt(1/F.ivm)-d)/e)[g]
    q=least_squares(r,[x-X,y-Y,1.,0.],bounds=([x-X-3,y-Y-3,-20,-50],[x-X+3,y-Y+3,50,50]),x_scale=[.1,.1,.1,1]); C=np.linalg.pinv(q.jac.T@q.jac); return X+q.x[0],Y+q.x[1],q.x[2]*f0,np.sqrt(C[2,2])*f0,np.sqrt(C[0,0]),np.sqrt(C[1,1]),2*q.cost/(g.sum()-4),q.x[3]
def build(F,sn_lo=150,nmax=60):
    o=sep.extract(F.a,4.0,err=1/np.sqrt(F.ivm),mask=F.bad,minarea=6); sn=o['flux']/(np.sqrt(np.pi)*F.f/np.sqrt(F.ivm)); 
    r,_=sep.flux_radius(F.a,o['x'],o['y'],np.full(len(o),3*F.f),.5,normflux=o['flux']); lo=(sn>60)&(o['peak']<.7*F.sat)&(o['flag']==0); 
    # stellar locus of the half-light radius: mode of the bright isolated detections
    h=np.histogram(r[lo],bins=np.arange(.3*F.f,1.2*F.f,.12)); k=np.argmax(np.convolve(h[0],[1,1,1],'same')); r0=h[1][k]+.06; r0=np.median(r[lo&(abs(r-r0)<.3)]); star=lo&(abs(r-r0)<.12*r0)&(sn>sn_lo)
    ed=(o['x']>H+2)&(o['x']<F.a.shape[1]-H-3)&(o['y']>H+2)&(o['y']<F.a.shape[0]-H-3); I=[]
    for i in np.where(star&ed)[0]:
        q=np.hypot(o['x']-o['x'][i],o['y']-o['y'][i]); q[i]=99
        if q.min()<H+2: continue
        d,v,_,_=F.cut(o['x'][i],o['y'][i])
        if (v<=0).any(): continue
        I.append(i)
    I=sorted(I,key=lambda i:-sn[i])[:nmax]; pos=[(o['x'][i],o['y'][i],o['flux'][i]) for i in I]
    P=PSF(np.exp(-(xx**2+yy**2)/(2*(F.f/2.355)**2))/(2*np.pi*(F.f/2.355)**2))
    for it in range(8):
        S=[];np_=[]
        for x,y,f in pos:
            q=psffit(F,P,x,y,f)
            if q is None: continue
            x,y,f=q[:3]; np_.append((x,y,f)); d,v,X,Y=F.cut(x,y); S.append(map_coordinates((d-q[7]/np.sqrt(F.ivm))/f,[yy+y-Y+H,xx+x-X+H],order=3,mode='nearest'))
        S=np.array(S); m=np.median(S,0); s=1.48*np.median(abs(S-m),0)+1e-7; W=abs(S-m)<3*s; m=(S*W).sum(0)/np.maximum(W.sum(0),1); 
        rr=np.hypot(xx,yy); m-=np.median(m[rr>H-1]); m*=np.clip((H-rr)/2,0,1); m/=m.sum()
        # recentre so that the PSF peak position is the Gaussian-weighted centre
        G=np.exp(-(xx**2+yy**2)/(2*(F.f/2.355)**2)); cx,cy=(m*G*xx).sum()/(m*G).sum(),(m*G*yy).sum()/(m*G).sum(); m=map_coordinates(m,[yy+2*cy,xx+2*cx]+np.array([[[H]],[[H]]]) if False else [yy+2*cy+H,xx+2*cx+H],order=3); m/=m.sum(); P=PSF(m); pos=np_
    return P,o,sn,r,r0,len(pos)
def stars(F,P,k,o,sn,r,r0):
    G=json.load(open(D+f'dat/gaia_{k}.json')); G=[g for g in G if g['pmra'] not in('','null')]; t=Time(F.mid,format='mjd',scale='utc')
    c=SkyCoord([fl(g['ra']) for g in G]*U.deg,[fl(g['dec']) for g in G]*U.deg,pm_ra_cosdec=[fl(g['pmra']) for g in G]*U.mas/U.yr,pm_dec=[fl(g['pmdec']) for g in G]*U.mas/U.yr,obstime=Time(2016.0,format='jyear',scale='tcb')).apply_space_motion(new_obstime=t); mag=np.array([fl(g['phot_g_mean_mag']) for g in G]); aen=np.array([fl(g['ruwe']) for g in G])
    L=json.load(open(D+f'dat/ls_{k}.json')); lc=SkyCoord([fl(g['ra']) for g in L]*U.deg,[fl(g['dec']) for g in L]*U.deg); fg,fr=(np.array([fl(g[f'flux_{b}']) for g in L]) for b in 'gr'); gr=-2.5*np.log10(np.clip(fg,1e-3,None)/np.clip(fr,1e-3,None))
    u=(sn>30)&(o['peak']<.75*F.sat)&(abs(r-r0)<.25*r0)&(o['flag']==0); ra,de=F.w.all_pix2world(o['x'][u],o['y'][u],0); s=SkyCoord(ra*U.deg,de*U.deg); i,sep_,_=s.match_to_catalog_sky(c); g=(sep_.arcsec<1.)&(aen[i]<1.4)&(mag[i]>16.5)&(mag[i]<20.); ii=np.where(u)[0][g]; i=i[g]
    # colour: Legacy star nearest to the Gaia star
    jl,dl,_=c[i].match_to_catalog_sky(lc); q=(dl.arcsec<.6)&(gr[jl]>-.3)&(gr[jl]<1.9); ii,i,jl=ii[q],i[q],jl[q]; rows=[]
    for a,b,l in zip(ii,i,jl):
        m=psffit(F,P,o['x'][a],o['y'][a],o['flux'][a])
        if m is None or m[6]>6: continue
        rr,dd=F.w.all_pix2world(m[0],m[1],0); q=c[b]; rows.append(((q.ra.deg-rr)*np.cos(np.radians(dd))*3600,(q.dec.deg-dd)*3600,m[0],m[1],m[2],m[3],gr[l],mag[b],l,np.hypot(m[4],m[5])*.263/1.41,rr,dd))
    return np.array(rows)
def tie(F,R,x,y,cut=1.e9):
    X,Y=(R[:,2]-x)/1000,(R[:,3]-y)/1000; use=np.hypot(X,Y)*1000<cut; X,Y,Q=X[use],Y[use],R[use]; e=np.hypot(Q[:,9],.010); A=np.c_[np.ones(len(Q)),X,Y,Q[:,6]-GR]; out=[]
    for n in (0,1):
        w=np.ones(len(Q))
        for _ in range(40):
            W=w/e**2; C=np.linalg.inv(A.T@(A*W[:,None])); c=C@(A.T@(W*Q[:,n])); z=(Q[:,n]-A@c)/e; s=1.48*np.median(abs(z-np.median(z))); w=np.minimum(1,1.345*max(s,.3)/np.maximum(abs(z),1e-9))
        rs=Q[:,n]-A@c; out.append((c[0],np.sqrt(C[0,0])*max(1,s),1.48*np.median(abs(rs)),c[3],np.sqrt(np.mean(rs**2))))
    return out,len(Q)
def one(k,ccd,ra,de,F=None,keep=False):
    F=F or Frame(ccd); P,o,sn,r,r0,nb=build(F); R=stars(F,P,k,o,sn,r,r0); x,y=map(float,F.w.all_world2pix(ra,de,0)); T=psffit(F,P,x,y); t,n=tie(F,R,T[0],T[1]); rr,dd=F.w.all_pix2world(T[0],T[1],0); dd=float(dd)+t[1][0]/3600; rr=float(rr)+t[0][0]/3600/np.cos(np.radians(dd))
    out=dict(code='B',ra=rr,dec=dd,x=T[0],y=T[1],flux=T[2],eflux=T[3],snr=T[2]/T[3],fit_ex=T[4]*.263,fit_ey=T[5]*.263,chi2=T[6],n_gaia=n,n_psf=nb,mad_E=t[0][2],mad_N=t[1][2],rms_E=t[0][4],rms_N=t[1][4],tie_E=t[0][1],tie_N=t[1][1],color_E=t[0][3],color_N=t[1][3],off=(t[0][0],t[1][0]),mid=F.mid)
    return (out,F,P,R) if keep else out
if __name__=='__main__':
    from measA import LIST
    V=json.load(open('/home/user/tess-moving-objects/results/followup/peak3_astrometry_v2.json'))['observations']; V={v['image'][4:]:v for v in V}; res={}
    A=json.load(open(D+'dat/A.json'))
    for k,ccd in LIST:
        v=V[k]; 
        try: r=one(k,ccd,v['ra_deg'],v['dec_deg'])
        except FileNotFoundError: continue
        res[k]=r; c=np.cos(np.radians(v['dec_deg'])); a=A.get(k)
        print(k,ccd,'%.7f %.7f n %d psf* %d mad %.3f %.3f tie %.3f %.3f col %.3f %.3f S/N %.1f chi2 %.2f fiterr %.3f %.3f | B-v2 %+.3f %+.3f'%(r['ra'],r['dec'],r['n_gaia'],r['n_psf'],r['mad_E'],r['mad_N'],r['tie_E'],r['tie_N'],r['color_E'],r['color_N'],r['snr'],r['chi2'],r['fit_ex'],r['fit_ey'],(r['ra']-v['ra_deg'])*c*3600,(r['dec']-v['dec_deg'])*3600),'| A-B %+.3f %+.3f'%((a['ra']-r['ra'])*c*3600,(a['dec']-r['dec'])*3600) if a else '',flush=True)
    json.dump(res,open(D+'dat/B.json','w'),indent=1)
