"""Time and place test on numbered asteroids: JPL sb_ident for the field of an exposure, the chip from the Legacy listing, Horizons (W84, middle of exposure), same measuring code."""
import requests; from m5 import *
from datetime import datetime
def ident(ra,dec,mid,hw=.85,v=20.8):
    h=ra/15; hm=lambda v:f'{int(v):02d}-{int(v%1*60):02d}-{(v*60%1)*60:05.2f}'
    q={'mpc-code':'W84','obs-time':Time(mid,format='mjd').strftime('%Y-%m-%d_%H:%M:%S'),'fov-ra-center':hm(h),'fov-dec-center':('M' if dec<0 else '')+hm(abs(dec)),'fov-ra-hwidth':f'{hw/np.cos(np.radians(dec)):.4f}','fov-dec-hwidth':f'{hw:.4f}','two-pass':'true','suppress-first-pass':'true','req-elem':'false','vmag-lim':str(v)}
    r=f.get('https://ssd-api.jpl.nasa.gov/sb_ident.api',q,170); return r.json()
def hor(num,mid):
    jd=mid+2400000.5; r=f.get('https://ssd.jpl.nasa.gov/api/horizons.api',dict(format='text',COMMAND=f"'{num};'",OBJ_DATA='NO',MAKE_EPHEM='YES',EPHEM_TYPE='OBSERVER',CENTER="'W84@399'",TLIST=f"'{jd:.9f}'",QUANTITIES="'1,3,9,36'",ANG_FORMAT='DEG',EXTRA_PREC='YES',CSV_FORMAT='YES',TIME_TYPE='UT'),90).text
    l=r[r.index('$$SOE')+5:r.index('$$EOE')].strip().split(','); l=[x.strip() for x in l]; return dict(ra=float(l[3]),dec=float(l[4]),dra=float(l[5]),ddec=float(l[6]),V=float(l[7]) if l[7] not in('n.a.','') else None,s3=(l[-3],l[-2]),raw=l)
if __name__=='__main__':
    AO=S5+('ast2.json' if 'tight' in sys.argv else 'ast.json'); TI='tight' in sys.argv; sys.argv=[a for a in sys.argv if a!='tight']
    LT=[(e['image'],e) for e in json.load(open(S5+'extra.json')) ] if False else {e['name']:e for e in json.load(open(S5+'extra.json'))}; out=json.load(open(AO)) if __import__('os').path.exists(AO) else []
    for nm in sys.argv[1:]:
        e=LT[nm]; F0=fits.open(f.D+e['id']+'_image.fits'); mid=Time(F0[0].header['DATE-OBS'],scale='utc').mjd+F0[0].header['EXPTIME']/2/86400; ra0,de0=float(F0[-1].header['CRVAL1']),float(F0[-1].header['CRVAL2']); j=ident(ra0,de0,mid); D=[k for k in j if k.startswith('data')]; rows=[x for k in D for x in j[k]]; fld=j.get('fields_second',j.get('fields')); print(nm,ra0,de0,len(rows),fld,flush=True); n=0
        rows=[x for x in rows if x[0].strip()[0].isdigit() and not x[0].strip()[:5].endswith(' ') or x[0].strip().split()[0].isdigit()]; rate=lambda x:np.hypot(float(x[-2]),float(x[-1])); rows=[x for x in rows if x[0].strip().split()[0].isdigit() and 17<float(str(x[-4 if len(x)<9 else 6]).strip('N ') or 99)<20.6]; rows.sort(key=lambda x:-rate(x)); print(rows[:6],flush=True)
        for x in rows[:25 if TI else 9]:
            if n>=(4 if TI else 2): break
            num=x[0].strip().split()[0]
            try:
                E=hor(num,mid)
                if TI and max(float(z) for z in E['s3'])>.05: print(num,'orbit error',E['s3'],flush=True); continue
                if any(q['image']==nm and q['body'].startswith(num+' ') for q in out): continue
                L=[q for q in f.list_exposures(round(E['ra'],4),round(E['dec'],4),('ls-dr11','ls-dr10')) if q['name']==nm]
                if not L: print(num,'not on a chip served',flush=True); continue
                f.ccd(L[0]['lay'],L[0]['id']); F=load(L[0]['id']); P,o,sn,r=build(F); a,b=map(float,F.pix(E['ra'],E['dec'])); v=np.hypot(E['dra'],E['ddec']); q=fit(F,P,a,b,8.,rad=3*F.f); 
                if q is None: print(num,'no fit',flush=True); continue
                T=tie(tierows(F,P,o,sn,r,gaia(F,round(E['ra'],1),round(E['dec'],1))),q[0],q[1]); rr,dd=map(float,F.sky(q[0],q[1])); cd=np.cos(np.radians(dd)); ra,de=rr+T['dE']/3600/cd,dd+T['dN']/3600; dE,dN=(ra-E['ra'])*cd*3600,(de-E['dec'])*3600; al=(dE*E['dra']+dN*E['ddec'])/v; ac=(dE*E['ddec']-dN*E['dra'])/v; tr=v/3600*F.t; er=np.hypot(.02,np.hypot(q[4],q[5])/1.41*PIX)
                rec=dict(image=nm,body=x[0].strip(),chip=L[0]['id'],V=E['V'],rate=v,trail=tr,dE=dE,dN=dN,along=al,across=ac,sn=q[2]/q[3],err=er,n=T['n'],s3=E['s3'],dt_s=al/v*3600,edt_s=er/v*3600,detect_s=3*er/v*3600); out.append(rec); n+=1; print({k:(round(z,3) if isinstance(z,float) else z) for k,z in rec.items()},flush=True); json.dump(out,open(AO,'w'),indent=1)
            except Exception as ex: print(num,repr(ex)[:150],flush=True)
