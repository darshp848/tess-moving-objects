import sys, json, glob, os, warnings
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter, maximum_filter
from scipy.optimize import least_squares
warnings.filterwarnings('ignore')
R=sys.argv[1]
P=json.load(open('/home/user/tess-moving-objects/identity2/results/A13_all_passes.json'))
places=[(e['ccd'],e['peak']['ra'],e['peak']['dec'],e['mid'],e['peak']['sn']) for e in P]

def mad(a):
    a=a[np.isfinite(a)]; m=np.median(a); return 1.4826*np.median(np.abs(a-m)), m

def gfit(st):
    n=st.shape[0]; yy,xx=np.mgrid[:n,:n]
    def mod(p): return p[0]*np.exp(-((xx-p[1])**2+(yy-p[2])**2)/(2*p[3]**2))+p[4]
    p0=[st.max()-np.median(st), n//2, n//2, 2.0, np.median(st)]
    r=least_squares(lambda p:(mod(p)-st).ravel(), p0, bounds=([0,0,0,0.3,-np.inf],[np.inf,n,n,n,np.inf]))
    return r.x

def star_fwhm(img, sig0):
    # bright isolated unsaturated stars
    sm=gaussian_filter(img,1.0)
    s,m=mad(img[::7,::7]); 
    pk=(sm==maximum_filter(sm,size=25))&(sm>m+40*s)&(sm<m+2000*s)
    ys,xs=np.nonzero(pk); out=[]; pos=[]
    for y,x in list(zip(ys,xs))[:400]:
        if y<12 or x<12 or y>img.shape[0]-13 or x>img.shape[1]-13: continue
        st=img[y-10:y+11,x-10:x+11]
        if not np.all(np.isfinite(st)): continue
        try: p=gfit(st)
        except Exception: continue
        out.append(2.355*p[3]); pos.append((x-10+p[1],y-10+p[2],p[0]*2*np.pi*p[3]**2))
    return np.array(out), np.array(pos)

def measure(img, x0, y0, fw_px, scale, rsearch=1.5, label=''):
    half=int(60/scale)
    if not (np.isfinite(x0) and np.isfinite(y0)): return None
    xi,yi=int(round(x0)),int(round(y0))
    if xi<15 or yi<15 or xi>img.shape[1]-16 or yi>img.shape[0]-16: return None
    y1,y2=max(0,yi-half),min(img.shape[0],yi+half+1); x1,x2=max(0,xi-half),min(img.shape[1],xi+half+1)
    cut=img[y1:y2,x1:x2].astype(float)
    s,m=mad(cut); cut=cut-m
    cut=np.where(np.isfinite(cut),cut,0)
    f=gaussian_filter(cut, fw_px/2.355)
    fs,fm=mad(f)   # blank-sky spread of filtered map (median/MAD robust to sources)
    sn=(f-fm)/fs
    cx,cy=x0-x1,y0-y1
    yy,xx=np.mgrid[:cut.shape[0],:cut.shape[1]]
    d=np.hypot(xx-cx,yy-cy)*scale
    reg=d<=rsearch
    k=np.argmax(np.where(reg,sn,-1e9)); py,px=np.unravel_index(k,sn.shape)
    res=dict(sn_at_place=float(sn[int(round(cy)),int(round(cx))]), sn_peak=float(sn[py,px]), pix_noise=float(s))
    # sub-pixel centre and width by gaussian fit on raw stamp
    h=max(5,int(round(1.5*fw_px)))
    if py-h>=0 and px-h>=0 and py+h+1<=cut.shape[0] and px+h+1<=cut.shape[1]:
        st=cut[py-h:py+h+1,px-h:px+h+1]
        p=gfit(st)
        res.update(fx=float(px-h+p[1]+x1), fy=float(py-h+p[2]+y1), fwhm_px=float(2.355*p[3]), amp_over_noise=float(p[0]/s),
                   peak_pix_over_noise=float(st.max()/s), npix_gt2sig=int((st>2*s).sum()))
    # how many peaks of this S/N in the 1 arcmin cutout (local false-alarm feel)
    lm=(sn==maximum_filter(sn,size=int(max(3,fw_px))))
    res['n_peaks_ge_this_in_1arcmin']=int((lm&(sn>=res['sn_peak'])).sum())
    res['n_peaks_ge5_in_1arcmin']=int((lm&(sn>=5)).sum())
    return res

out=[]
for fn in sorted(glob.glob(R+'/img/*.fits')):
    name=os.path.basename(fn)[:-5]
    with fits.open(fn) as f:
        h0=f[0].header; h=f[1].header; img=f[1].data.astype(np.float32)
    w=WCS(h)
    scale=np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix)))*3600
    mjd=h0.get('MJD-OBS'); expt=h0.get('EXPTIME'); mid=mjd+expt/2/86400
    fws,pos=star_fwhm(img, 3)
    fw=float(np.median(fws)); 
    print(f'== {name} MJD-OBS {mjd:.7f} EXPTIME {expt} mid {mid:.7f} DATE-OBS {h0.get("DATE-OBS")} scale {scale:.3f} star FWHM {fw:.2f}px = {fw*scale:.2f}" (n={len(fws)}) hdr seeing {h.get("SEEING1")}',flush=True)
    for ccd,ra,dec,pmid,psn in places:
        x,y=w.all_world2pix(ra,dec,0)
        r=measure(img,float(x),float(y),fw,scale)
        if r is None: continue
        own = ccd.replace(' ','-')==name
        r.update(image=name, place_of=ccd, own=own, img_mid=mid, stated_mid=pmid if own else None, x=float(x), y=float(y), star_fwhm_px=fw, scale=scale, night_diff_days=mid-pmid)
        if 'fx' in r:
            ra2,dec2=w.all_pix2world(r['fx'],r['fy'],0)
            r['dE']=float((ra2-ra)*np.cos(np.radians(dec))*3600); r['dN']=float((dec2-dec)*3600); r['ra_meas']=float(ra2); r['dec_meas']=float(dec2)
        out.append(r)
        print(('OWN  ' if own else 'other'), ccd, f"dt={mid-pmid:+8.2f}d xy=({x:.0f},{y:.0f}) SNplace={r['sn_at_place']:.1f} SNpeak(1.5\")={r['sn_peak']:.1f}", 
              (f"dE={r['dE']:+.2f} dN={r['dN']:+.2f} fwhm/star={r['fwhm_px']/fw:.2f} peakpix/noise={r['peak_pix_over_noise']:.1f} npix>2s={r['npix_gt2sig']} peaks>=this in 1':{r['n_peaks_ge_this_in_1arcmin']}" if 'fx' in r else ''), (f"stated mid {pmid:.7f} diff {(mid-pmid)*86400:+.1f}s author SN {psn:.1f}" if own else ''),flush=True)
json.dump(out,open(R+'/measure_ls.json','w'),indent=1)
