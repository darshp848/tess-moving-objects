# known comet through the same ground code
import ap; ap.MK=(1.,1.25)
from mf import *
import re,archives as A
out=[]
for name,des in (('C/2019 E3 (ATLAS)','DES=C/2019 E3;CAP'),('C/2014 UN271','DES=C/2014 UN271;CAP'),('C/2017 K2','DES=C/2017 K2;CAP'),('C/2003 A2','DES=C/2003 A2;CAP'),('C/2018 W1?','DES=C/2016 E1;CAP'),('C/2020 F2','DES=C/2020 F2;CAP'),('C/2019 L3','DES=C/2019 L3;CAP'),('C/2016 Q2','DES=C/2016 Q2;CAP'),('C/2020 K1','DES=C/2020 K1;CAP')):
    q=dict(format='text',COMMAND=f"'{des}'",OBJ_DATA="'NO'",MAKE_EPHEM="'YES'",EPHEM_TYPE="'OBSERVER'",CENTER="'807'",START_TIME="'2014-01-01'",STOP_TIME="'2021-12-01'",STEP_SIZE="'5d'",QUANTITIES="'1,9,19'",CSV_FORMAT="'YES'",ANG_FORMAT="'DEG'")
    try: t=known.get('https://ssd.jpl.nasa.gov/api/horizons.api',q,tries=3).text; L=[x.split(',') for x in t.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')]
    except Exception as e: print(name,'no ephemeris',str(e)[:60]); continue
    from astropy.time import Time
    from datetime import datetime
    E_=[(Time(datetime.strptime(x[0].strip(),'%Y-%b-%d %H:%M')).mjd,float(x[3]),float(x[4]),x[5].strip(),float(x[7])) for x in L]; sel=[x for x in E_ if x[2]<33 and x[4]>7]; print(name,len(sel),'dates; T mag',sel[0][3] if sel else '',sel[-1][3] if sel else '',flush=True); n=0
    for m,ra,de,mag,r in sel[::4]:
        try: page=known.get('https://www.legacysurvey.org/viewer/exposures/',dict(ra=f'{ra:.5f}',dec=f'{de:.5f}',layer='ls-dr10'),tries=1,timeout=30).text
        except Exception: continue
        for ch,b,e,ref,mj in re.findall(r'/viewer/ccd/ls-dr10/([\w-]+)\.xhtml.*?>decam (\w) .*?, ([\d.]+) sec.*?(c4d_\d{6}_\d{6}).*?MJD ([\d.]+)',page,re.S):
            if abs(float(mj)-m)<10 and float(e)>=30 and ref not in [o[1] for o in out]: out.append((des,ref,b,float(e),float(mj)+float(e)/172800,mag,r)); n+=1
    print('   frames within 10 days',n,flush=True)
json.dump(out,open(SC/'cc.json','w'))
