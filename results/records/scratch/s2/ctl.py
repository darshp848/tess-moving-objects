from orb import *; import requests,re,warnings,os; warnings.filterwarnings('ignore'); from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import gaussian_filter
def G(*a,**k):
    import time
    for i in range(6):
        try: return requests.get(*a,**k)
        except requests.RequestException: time.sleep(4)
    raise SystemExit('cadc down')
NN=(2429596,2429597,2429598,2429599); os.makedirs('ctl',exist_ok=True)
def state_of(n):
    d=2.5
    for _ in range(3):
        r=G('https://ssd.jpl.nasa.gov/api/horizons.api',params=dict(format='text',COMMAND=f"'{n};'",OBJ_DATA="'NO'",MAKE_EPHEM="'YES'",EPHEM_TYPE="'VECTORS'",CENTER="'500@0'",TLIST=f"'{J0-d/C:.8f}'",TLIST_TYPE="'JD'",TIME_TYPE="'TDB'",VEC_TABLE="'2'",CSV_FORMAT="'YES'",REF_PLANE="'FRAME'",OUT_UNITS="'AU-D'"),timeout=60).text
        v=np.array([float(a) for a in r.split('$$SOE')[1].split('$$EOE')[0].split(',')[2:8]]); D=v[:3]-R0; d=np.linalg.norm(D)
    return v,J0-d/C
def sky(S,ep,h=2.):
    v,j0=S[0]; j=[e[0] for e in ep]; O=orbit.Orbits(np.repeat(v[None],2,0),np.array([j0,j0]),min(min(j),j0)-20,max(max(j),j0)+20,h=1.); return np.array([known.unit2sky(O.seen(a,b)[0]) for a,b in ep])
for n in (181492,428859,881386,458006,642829,786278,46764):
    p=state_of(n); m0=58706.5651896+30/86400; r,e=sky([p],[obs(m0,'cfht')],2.)[0][:,0]; out=[]
    j=G('https://ssd.jpl.nasa.gov/api/horizons.api',params=dict(format='text',COMMAND=f"'{n};'",OBJ_DATA="'NO'",MAKE_EPHEM="'YES'",EPHEM_TYPE="'OBSERVER'",CENTER="'568@399'",TLIST=f"'{m0+2400000.5:.8f}'",TLIST_TYPE="'JD'",QUANTITIES="'1'",ANG_FORMAT="'DEG'",EXTRA_PREC="'YES'",CSV_FORMAT="'YES'"),timeout=60).text.split('$$SOE')[1].split(','); cj=np.cos(np.radians(e)); print(n,'my route %.5f %.5f; minus JPL arcsec %.2f %.2f'%(r,e,(r-float(j[3]))*3600*cj,(e-float(j[4]))*3600))
    for q in NN:
        fn=f'ctl/{n}_{q}.fits'
        if not os.path.exists(fn):
            x=G('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync',params=dict(ID=f'cadc:CFHT/{q}p.fits.fz',CIRCLE=f'{r:.5f} {e:.5f} 0.008'),timeout=(10,120))
            if not x.ok or len(x.content)<5000: out.append(f'no data {x.status_code}'); continue
            open(fn,'wb').write(x.content)
        h=fits.open(fn); mm=h[-1].header['MJD-OBS']+30/86400; r1,e1=sky([p],[obs(mm,'cfht')],2.)[0][:,0]
        for u in [q for q in h if q.data is not None]:
            a=u.data.astype(float); a[a<=0]=np.nan; a-=np.nanmedian(a); x0,y0=map(float,WCS(u.header).all_world2pix(r1,e1,0)); 
            if not(12<x0<a.shape[1]-12 and 12<y0<a.shape[0]-12): out.append('%s at px %.0f %.0f of %s'%(u.name,x0,y0,a.shape[::-1])); continue
            g=gaussian_filter(np.nan_to_num(a),1.7); s=1.48*np.median(abs(g)); X,Y=int(round(x0)),int(round(y0)); c=g[Y-11:Y+12,X-11:X+12]; k=np.unravel_index(c.argmax(),c.shape); out.append('S/N %.0f at %.1f" (%s)'%(c.max()/s,np.hypot(k[1]-11+X-x0,k[0]-11+Y-y0)*.187,u.name))
    print('   ',out,flush=True)
