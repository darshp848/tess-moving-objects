import sys,json,requests,re
from concurrent.futures import ThreadPoolExecutor
def hz(des,site,mids):
    """astrometric RA/Dec (deg) at list of UTC JDs from Horizons"""
    p=dict(format='json',COMMAND=f"'{des};'",OBJ_DATA='NO',MAKE_EPHEM='YES',EPHEM_TYPE='OBSERVER',CENTER=f"'{site}@399'",TLIST=' '.join("'%.8f'"%m for m in mids),TLIST_TYPE='JD',TIME_TYPE='UT',QUANTITIES="'1,3,9,36'",ANG_FORMAT='DEG',EXTRA_PREC='YES',CSV_FORMAT='YES')
    for _ in range(3):
        try:
            t=requests.get('https://ssd.jpl.nasa.gov/api/horizons.api',params=p,timeout=40,headers={'User-Agent':'python-astro-client'}).json()['result']
            L=t.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines(); return [l.split(',') for l in L]
        except Exception as e: err=repr(e)[:80]
    return err
if __name__=='__main__':
    from astropy.time import Time
    print(hz('30074','695',[Time('2015-11-24T08:48:28.05').jd]))
