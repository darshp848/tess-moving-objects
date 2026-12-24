"""Two DECam nights from Data Lab CCDs: source test and relative photometry. python pair.py NAME STATE refA,mjdA refB,mjdB"""
import numpy as np, sys, json, warnings
sys.path.insert(0,'/home/user/review7'); import orb, dlab
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter, maximum_filter
warnings.filterwarnings('ignore')
name,sf=sys.argv[1],sys.argv[2]; S=np.load(sf); t0,s=S[0],S[1:]
N=[]
for a in sys.argv[3:5]:
    ref,ra0,de0=a.split(','); o=dlab.get(ref,float(ra0),float(de0)); d,h=o['ooi']; m=o['ood'][0] if 'ood' in o else np.zeros(d.shape)
    # primary header values are merged into the extension header by the service? take what exists
    mjd=float(h['MJD-OBS'])+float(h['EXPTIME'])/172800; jd,ob=orb.obs_pos([mjd],'W84'); P=orb.Prop(s,t0,jd[0]-1,jd[0]+1); ra,de,_=orb.radec(P,jd,ob)
    w=WCS(h); fw=float(h.get('FWHM') or 5.0); sg=fw/2.355; bad=~np.isfinite(d)|(m>0)
    # flag 7 of the mask marks transients (worker D's note); keep those pixels
    bad7=~np.isfinite(d)|((m>0)&(m!=7))
    med=np.median(d[~bad]); x,y=map(float,w.all_world2pix(ra[0],de[0],0)); H=700; xi,yi=int(round(x)),int(round(y)); y0,x0=max(0,yi-H),max(0,xi-H)
    sub=np.where(bad7,0,d-med)[y0:yi+H+1,x0:xi+H+1]; bsub=bad7[y0:yi+H+1,x0:xi+H+1]; msub=m[y0:yi+H+1,x0:xi+H+1]
    G=gaussian_filter(sub,sg); G-=np.median(G[~bsub]); sd=1.4826*np.median(np.abs(G[~bsub])); 
    N.append(dict(ref=ref,mjd=mjd,ra=float(ra[0]),de=float(de[0]),w=w,x0=x0,y0=y0,sub=sub,bad=bsub,mask=msub,G=G,sd=sd,fw=fw,sg=sg,x=x-x0,y=y-y0,zp=float(h.get('MAGZERO') or np.nan),exptime=float(h['EXPTIME']),detpos=h.get('DETPOS'),shape=d.shape,xfull=x,yfull=y))
    print('%s %s: mid MJD %.5f, place %.6f %+.6f at CCD pixel (%.0f, %.0f) of %s, seeing %.2f px, MAGZERO %.3f, exptime %.0f'%(ref,h.get('DETPOS'),mjd,ra[0],de[0],x,y,d.shape[::-1],fw,N[-1]['zp'],N[-1]['exptime']))
def pix(n,ra,de): x,y=n['w'].all_world2pix(ra,de,0); return float(x)-n['x0'],float(y)-n['y0']
def aper(n,x,y,k=1.5):
    if not (np.isfinite(x) and np.isfinite(y)): return None
    r=k*n['fw']; xi,yi=int(round(x)),int(round(y)); R=int(6*n['fw'])+2
    if not(R<xi<n['sub'].shape[1]-R and R<yi<n['sub'].shape[0]-R): return None
    b=n['sub'][yi-R:yi+R+1,xi-R:xi+R+1]; bb=n['bad'][yi-R:yi+R+1,xi-R:xi+R+1]; yy,xx=np.indices(b.shape); rr=np.hypot(xx-R-(x-xi),yy-R-(y-yi)); ap=rr<=r; ring=(rr>3.5*n['fw'])&(rr<=5.5*n['fw'])&~bb
    if bb[ap].any() or ring.sum()<50: return None
    sky=np.median(b[ring]); rms=1.4826*np.median(np.abs(b[ring]-sky)); f=(b[ap]-sky).sum(); e=np.sqrt(ap.sum()*rms**2*(1+ap.sum()/ring.sum())+max(f,0)/4.0); return f,e
def peak(n,x,y,rad_px):
    yy,xx=np.indices(n['G'].shape); h=np.hypot(xx-x,yy-y)<=rad_px; i=np.argmax(np.where(h,n['G'],-1e30)); j=np.unravel_index(i,n['G'].shape); return j
def centroid(n,j):
    r=int(2*n['sg'])+1; b=n['sub'][j[0]-r:j[0]+r+1,j[1]-r:j[1]+r+1]; yy,xx=np.indices(b.shape); b=np.clip(b,0,None); t=b.sum(); return j[1]-r+(b*xx).sum()/t, j[0]-r+(b*yy).sum()/t
def width(n,cx,cy):
    r=int(3*n['sg']); xi,yi=int(round(cx)),int(round(cy)); b=n['sub'][yi-r:yi+r+1,xi-r:xi+r+1]; yy,xx=np.indices(b.shape); ap=np.hypot(xx-r,yy-r)<=r; f=np.where(ap,b,0); t=f.sum()
    if t<=0: return np.nan
    mx=(f*xx).sum()/t; my=(f*yy).sum()/t; v=(f*((xx-mx)**2+(yy-my)**2)).sum()/t/2; return 2.355*np.sqrt(v)/n['fw'] if v>0 else np.nan
# stars common to both nights
def stars(n):
    sn=n['G']/n['sd']; pk=(sn==maximum_filter(sn,size=int(4*n['fw'])|1))&(sn>40); out=[]
    for yy,xx in zip(*np.where(pk)):
        if n['sub'][yy,xx]>25000: continue
        if n['bad'][yy,xx]: continue
        try: cx,cy=centroid(n,(yy,xx))
        except Exception: continue
        a=aper(n,cx,cy)
        if a is None or a[0]<=0: continue
        w_=width(n,cx,cy)
        if not(0.75<w_<1.3): continue
        r_,d_=n['w'].all_pix2world(cx+n['x0'],cy+n['y0'],0); out.append((float(r_),float(d_),a[0],a[1]))
    return np.array(out)
A,B=N; sa,sb=stars(A),stars(B); c=np.cos(np.radians(A['de'])); dz=[]
for r_,d_,f,e in sa:
    dd=np.hypot((sb[:,0]-r_)*c,sb[:,1]-d_)*3600 if len(sb) else np.array([9])
    if len(sb) and dd.min()<0.4: k=dd.argmin(); dz.append(-2.5*np.log10(sb[k,2]/f))
dz=np.array(dz); zoff=np.median(dz) if len(dz) else np.nan; zerr=1.4826*np.median(np.abs(dz-zoff))/np.sqrt(max(len(dz),1)) if len(dz) else np.nan
print('stars: %d and %d, common %d; instrumental magnitude B minus A of the same stars: median %+.3f, scatter %.3f; from the headers %.3f'%(len(sa),len(sb),len(dz),zoff,1.4826*np.median(np.abs(dz-zoff)) if len(dz) else np.nan,-(B['zp']-A['zp'])))
res=[]; rng=np.random.default_rng(5)
for n,o in ((A,B),(B,A)):
    scale=np.sqrt(abs(np.linalg.det(n['w'].pixel_scale_matrix)))*3600; sn=n['G']/n['sd']; j=peak(n,n['x'],n['y'],1.0/scale); cx,cy=centroid(n,j); r_,d_=n['w'].all_pix2world(cx+n['x0'],cy+n['y0'],0)
    ox,oy=pix(o,float(r_),float(d_)); jo=peak(o,ox,oy,0.6/scale); osn=float(o['G'][jo]/o['sd']); a=aper(n,cx,cy); wd=width(n,cx,cy)
    # neighbours: peaks S/N >= 4 within 3 arcsec in either night, other than the source
    yy,xx=np.indices(sn.shape); near=(np.hypot(xx-cx,yy-cy)*scale<=3)&(np.hypot(xx-cx,yy-cy)*scale>1.2); nb=float(sn[near].max()); yo,xo=np.indices(o['G'].shape); nbo=float((o['G']/o['sd'])[np.hypot(xo-ox,yo-oy)*scale<=3].max())
    mk=n['mask'][int(cy)-6:int(cy)+7,int(cx)-6:int(cx)+7]; edge=min(n['xfull'],n['shape'][1]-n['xfull'],n['yfull'],n['shape'][0]-n['yfull'])
    npass=0; import os
    for _ in range(int(os.environ.get('NSHIFT','50'))):
        ang=rng.uniform(0,6.283); rr=rng.uniform(15,60)/scale; jx=peak(n,n['x']+rr*np.cos(ang),n['y']+rr*np.sin(ang),1.0/scale)
        if sn[jx]>=5:
            rr_,dd_=n['w'].all_pix2world(jx[1]+n['x0'],jx[0]+n['y0'],0); qx,qy=pix(o,float(rr_),float(dd_)); jq=peak(o,qx,qy,0.6/scale); npass+=(o['G'][jq]/o['sd']<3.5)
    amp=n['G'][j]*4*np.pi*n['sg']**2
    r=dict(ref=n['ref'],mjd_mid=n['mjd'],pred=(n['ra'],n['de']),sn_exact=float(sn[int(round(n['y'])),int(round(n['x']))]),sn_peak=float(sn[j]),dE=float((r_-n['ra'])*c*3600),dN=float((d_-n['de'])*3600),ra=float(r_),dec=float(d_),width=float(wd),other_night_sn=osn,neighbour_sn_within3=nb,other_night_max_within3=nbo,mask_values_near=sorted(set(int(v) for v in mk.ravel())),edge_px=float(edge),shift_pass=int(npass),aper_flux=None if a is None else float(a[0]),aper_err=None if a is None else float(a[1]),mag_aper=None if a is None or a[0]<=0 else float(n['zp']-2.5*np.log10(a[0])),mag_psf=float(n['zp']-2.5*np.log10(amp)) if amp>0 else None,depth5_psf=float(n['zp']-2.5*np.log10(5*n['sd']*4*np.pi*n['sg']**2)))
    res.append(r); print(json.dumps({k:(round(v,3) if isinstance(v,float) else v) for k,v in r.items()}),flush=True)
    yc,xc=int(round(n['y'])),int(round(n['x'])); np.savez('cut/%s_%s.npz'%(name,n['ref'][:17]),im=n['sub'][yc-40:yc+41,xc-40:xc+41],sn=sn[yc-40:yc+41,xc-40:xc+41],oth=np.array([(o['G']/o['sd'])[int(round(pix(o,n['ra'],n['de'])[1]))-40:int(round(pix(o,n['ra'],n['de'])[1]))+41,int(round(pix(o,n['ra'],n['de'])[0]))-40:int(round(pix(o,n['ra'],n['de'])[0]))+41]]))
ra_,rb_=res
if ra_['aper_flux'] and rb_['aper_flux'] and ra_['aper_flux']>0 and rb_['aper_flux']>0:
    ia=-2.5*np.log10(ra_['aper_flux']); ib=-2.5*np.log10(rb_['aper_flux']); ea=1.0857*ra_['aper_err']/ra_['aper_flux']; eb=1.0857*rb_['aper_err']/rb_['aper_flux']; dm=(ib-zoff)-ia
    print('JUMP: magnitude of night B minus night A, tied to common stars: %+.2f +- %.2f (errors %.2f, %.2f, tie %.3f) = %.1f sigma'%(dm,np.hypot(np.hypot(ea,eb),zerr),ea,eb,zerr,abs(dm)/np.hypot(np.hypot(ea,eb),zerr)))
    amp_dm=(rb_['mag_psf']-ra_['mag_psf']) if ra_['mag_psf'] and rb_['mag_psf'] else None; print('   same from the matched filter and header zero points: %s'%(None if amp_dm is None else round(amp_dm,2)))
else: print('JUMP: aperture flux not measurable in one night',ra_['aper_flux'],rb_['aper_flux'])
json.dump(res,open(name+'_pair.json','w'),default=float)
