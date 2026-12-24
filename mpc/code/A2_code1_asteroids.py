"""Known asteroids measured with the same program against JPL Horizons (astrometric place, site code, at the middle of the exposure)."""
import sys,json,re,requests,numpy as np; sys.path.insert(0,'/tmp/w/A2_c1/code')
import A2_code1 as C
from astropy.time import Time
def hor(num,stn,ts,name=None):
    q=dict(format='text',COMMAND=f"'{num};'",OBJ_DATA='NO',MAKE_EPHEM='YES',EPHEM_TYPE='OBSERVER',CENTER=f"'{stn}@399'",TLIST=' '.join(f"'{t:.9f}'" for t in ts),TLIST_TYPE='JD',TIME_TYPE='UT',QUANTITIES="'1,3,9,36'",ANG_FORMAT='DEG',EXTRA_PREC='YES',CSV_FORMAT='YES')
    for k in range(4):
        try:
            t=requests.get('https://ssd.jpl.nasa.gov/api/horizons.api',params=q,headers={'User-Agent':'generic-client/1.0'},timeout=60).text; b=t.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines(); break
        except Exception as e: err=t[-300:] if 't' in dir() else repr(e)
    else: raise IOError(err)
    nm=re.search(r'Target body name: (.*?)\s{2,}',t).group(1); O=[]
    for l in b: v=[x.strip() for x in l.split(',')]; O.append([float(v[3]),float(v[4]),float(v[5]),float(v[6]),float(v[7]) if v[7] not in('n.a.','') else np.nan,v[-4:]])
    return nm,O
def one(image,load,key,num,ra,de):
    im=load(); C.prepare(im,key,ra,de); mid=im['mid']
    nm,O=hor(num,im['stn'],[mid.utc.jd])
    if 'tmid' in im:
        for _ in range(2): x,y=im['s2p'](O[0][0],O[0][1]); mid=im['tmid'](float(y)); nm,O=hor(num,im['stn'],[mid.utc.jd])
    p=O[0]; o=C.measure(im,p[0],p[1],ninj=60); c=np.cos(np.radians(p[1])); dE=(o['ra_deg']-p[0])*c*3600; dN=(o['dec_deg']-p[1])*3600; vE,vN=p[2]/3600,p[3]/3600; v=np.hypot(vE,vN)   # arcsec per second (RA rate has cos Dec)
    sE,sN=np.hypot(np.hypot(o['centroid_ra'],im['tie'][0]),.02),np.hypot(np.hypot(o['centroid_dec'],im['tie'][1]),.02); W=(vE/sE)**2+(vN/sN)**2; dt=(dE*vE/sE**2+dN*vN/sN**2)/W; st=W**-.5; mid.precision=3
    r=dict(image=image,name=nm,stn=im['stn'],band=im['band'],utc_mid=mid.isot+'Z',V=p[4],dra=round(dE,4),ddec=round(dN,4),err_ra=round(float(sE),4),err_dec=round(float(sN),4),rate_arcsec_h=round(v*3600,2),rate_ra=p[2],rate_dec=p[3],time_offset_s=round(float(dt),2),time_offset_err_s=round(float(st),2),time_error_detectable_s=round(float(3*st),2),sn=round(o['sn'],1),n_gaia=im['n_gaia'],exptime_s=im['exptime'],horizons_unc=p[5],across_arcsec=round(float((dE*vN-dN*vE)/v),4)); print(json.dumps(r),flush=True); return r
if __name__=='__main__':
    J=json.load(open(sys.argv[1])); out=sys.argv[2]; R=[]
    for q in J:
        a=q['load']; ld={'v':lambda:C.load_decam_viewer(a[1],mask=False),'n':lambda:C.load_noirlab(a[1]),'s':lambda:C.load_sdss(*a[1:]),'p':lambda:C.load_ps1(a[1],q['ra'],q['dec'])}[a[0]]
        try: R.append(one(q['image'],ld,q['cat'],q['num'],q['ra'],q['dec']))
        except Exception as e: import traceback; traceback.print_exc(limit=2); print(q['image'],repr(e)[:300],flush=True)
        json.dump(R,open(out,'w'),default=float)
