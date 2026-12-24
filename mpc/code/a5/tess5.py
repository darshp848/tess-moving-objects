"""TESS places of the blind peaks (S7, S34, S61) against the ground-only orbit, seen from the spacecraft (JPL Horizons), then a fit with both."""
import re,requests; from orb import *; from astropy.wcs import Sip
R=f.D+'../../wt/lead/results/records/review_s7_s6/'; B='https://stpubdata.s3.amazonaws.com/'
PK=json.load(open(S5+'tess_peaks.json'))
def hdr(sec):
    p=R+f'hdr_s{sec:04d}_1_4.json'; g=S5+f'hdr_{sec}.json'
    if os.path.exists(p): return json.load(open(p))
    if os.path.exists(g): return json.load(open(g))
    q=lambda pre:requests.get(B,params={'list-type':'2','prefix':pre,'delimiter':'/'},timeout=60).text; days=[]
    for y in re.findall(r'<Prefix>(tess/public/ffi/s%04d/\d+/)</Prefix>'%sec,q('tess/public/ffi/s%04d/'%sec)): days+=re.findall(r'<Prefix>(%s\d+/)</Prefix>'%y,q(y))
    d=sorted(days)[len(days)//2+3]
    for k in re.findall('<Key>(.*?ffic.fits)</Key>',requests.get(B,params={'list-type':'2','prefix':d+'1-4/'},timeout=60).text)[::9]:
        import io; h=fits.open(io.BytesIO(requests.get(B+k,headers={'Range':'bytes=0-120000'},timeout=60).content),lazy_load_hdus=True,ignore_missing_end=True)[1].header
        if 'CRVAL1' in h: H={c.keyword:c.value for c in h.cards if c.keyword not in('COMMENT','HISTORY','')}; json.dump(H,open(g,'w')); return H
def wcs(sec):
    h=fits.Header()
    for k,v in hdr(sec).items():
        if k[0]!='_' and len(k)<=8:
            try: h[k]=v
            except Exception: pass
    w=WCS(h).celestial; w.sip=Sip(w.sip.a,w.sip.b,w.sip.ap,w.sip.bp,w.sip.crpix-np.array([44.,0])); w.wcs.crpix[0]-=44; return w
def tesspos(jd):
    p=S5+'tesspos_%.3f.json'%jd
    if not os.path.exists(p):
        u=f.get('https://ssd.jpl.nasa.gov/api/horizons.api',dict(format='text',COMMAND="'-95'",EPHEM_TYPE='VECTORS',CENTER="'500@0'",TLIST=f"'{jd:.6f}'",TLIST_TYPE='JD',OUT_UNITS='AU-D',REF_PLANE='FRAME',CSV_FORMAT='YES',OBJ_DATA='NO',VEC_TABLE='2')).text; json.dump([float(z) for z in u[u.index('$$SOE')+5:u.index('$$EOE')].strip().split(',')[2:5]],open(p,'w'))
    return np.array(json.load(open(p)))
import os
if __name__=='__main__':
    ex=json.load(open(S5+'excluded_names.json')); M=rd(ex); x,C,r,c2=go(M,X0); jd=np.array([t['btjd']+2457000. for t in PK]); OB=np.array([tesspos(j) for j in jd]); p=O.pred(x,jd,OB); sky=[]; 
    for t,q in zip(PK,p):
        w=wcs(t['sec']); a,b=w.all_world2pix(q[0],q[1],0); s=w.all_pix2world(t['x'],t['y'],0); sky.append(s); print('S%d pixel of the orbit %.2f %.2f, peak %.2f %.2f, orbit minus peak %+.2f %+.2f px; on the sky %+.1f %+.1f arcsec'%(t['sec'],a,b,t['x'],t['y'],a-t['x'],b-t['y'],(q[0]-s[0])*np.cos(np.radians(q[1]))*3600,(q[1]-s[1])*3600))
    # joint fit, TESS error 0.3 px = 6 arcsec
    a=lambda k:np.array([m[k] for m in M]); j2,o2=O.setup(a('mjd_mid')); J=np.r_[j2,jd]; OBS=np.r_[o2,OB]; sky=np.array(sky); ra=np.r_[a('ra'),sky[:,0]]; de=np.r_[a('dec'),sky[:,1]]; sE=np.r_[a('e_ra'),np.full(len(jd),6.)]; sN=np.r_[a('e_dec'),np.full(len(jd),6.)]; cd=np.cos(np.radians(de)); g=lambda z:(lambda p:np.r_[(ra-p[:,0])*cd*3600/sE,(de-p[:,1])*3600/sN])(O.pred(z,J,OBS)); q=O.least_squares(g,x,x_scale=[1e-3]*3+[1e-6]*3,xtol=1e-13,ftol=1e-10,diff_step=1e-6); print('with TESS: chi2 %.2f for %d numbers (ground alone %.2f)'%(2*q.cost,2*len(J),c2),{k:round(float(v),5) for k,v in el(q.x).items()}); print('ground:',{k:round(float(v),5) for k,v in el(x).items()})
