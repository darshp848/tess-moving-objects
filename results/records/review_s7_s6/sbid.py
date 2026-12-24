import numpy as np, sys, re, requests, warnings
sys.path.insert(0,'/home/user/review7'); import orb
from astropy.time import Time
warnings.filterwarnings('ignore')
name=sys.argv[1]; S=np.load(name+'_state.npy'); t0,s=S[0],S[1:]; UA={'User-Agent':'research-script/1.0'}
def sep(a1,d1,a2,d2):
    a1,d1,a2,d2=map(np.radians,(a1,d1,a2,d2)); return np.degrees(np.arccos(np.clip(np.sin(d1)*np.sin(d2)+np.cos(d1)*np.cos(d2)*np.cos(a1-a2),-1,1)))
for date in sys.argv[2:]:
    jd=Time(date,scale='utc').tdb.jd; P=orb.Prop(s,t0,jd-1,jd+1); e=np.array([orb.earth(jd)]); a_,d_,_=orb.radec(P,np.array([jd]),e); ra,de=a_[0],d_[0]
    hh=ra/15; rs='%02d-%02d-%05.2f'%(int(hh),int(hh*60)%60,(hh*3600)%60); ad=abs(de); ds=('M' if de<0 else '')+'%02d-%02d-%04.1f'%(int(ad),int(ad*60)%60,(ad*3600)%60)
    for k in range(3):
        try:
            r=requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api',params={'sb-kind':'a','mpc-code':'500','obs-time':date.replace('T','_'),'fov-ra-center':rs,'fov-dec-center':ds,'fov-ra-hwidth':'0.25','fov-dec-hwidth':'0.25','two-pass':'true','mag-required':'false'},headers=UA,timeout=240).json(); break
        except Exception as ex: r=None
    if r is None: print('   %s: no answer in three tries'%date); continue
    Dd=r.get('data_second_pass') or r.get('data_first_pass') or []; out=[]
    for row in Dd:
        h_,m_,s_=row[1].split(':'); rr=(int(h_)+int(m_)/60+float(s_)/3600)*15; q=re.findall(r'[\d.]+',row[2]); sg=-1 if row[2].strip().startswith('-') else 1; dd_=sg*(float(q[0])+float(q[1])/60+float(q[2])/3600); out.append((int(round(float(sep(rr,dd_,ra,de))*3600)),row[0].strip()))
    out.sort(); print('   %s place %.5f %+.5f: %d bodies in the box; nearest (arcsec, name): %s %s'%(date,ra,de,len(Dd),out[:4],'' if 'n_first_pass' in r or Dd else str(r)[:150]),flush=True)
