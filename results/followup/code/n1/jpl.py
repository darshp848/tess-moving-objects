"""JPL small-body identification around N1 on several dates. jpl.py ORBIT.json"""
from lib import *
x,c,ep=load(sys.argv[1])
def sexa(ra,de): h=ra/15; m=(h%1)*60; a=abs(de); n=(a%1)*60; return '%02d-%02d-%05.2f'%(int(h),int(m),(m%1)*60),('M' if de<0 else '')+'%02d-%02d-%04.1f'%(int(a),int(n),(n%1)*60)
for dt in ('2009-12-13T06:35:35','2020-01-07T04:00:00','2022-01-14T08:00:00','2024-12-15T00:00:00'):
    m=Time(dt).mjd; r,d=sky(x[None],ep,[m,m+1/24],None,8.); mo=off(r[1,0],d[1,0],r[0,0],d[0,0]); a,b=sexa(r[0,0],d[0,0]); q={'mpc-code':'500','obs-time':f'{m+2400000.5:.5f}','fov-ra-center':a,'fov-dec-center':b,'fov-ra-hwidth':.25,'fov-dec-hwidth':.25,'two-pass':'true','suppress-first-pass':'true'}
    for k in range(4):
        try: j=requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api',params=q,timeout=(15,280),headers=UA).json(); break
        except Exception as e: j=dict(error=type(e).__name__)
    L=j.get('data_second_pass') or []; F=j.get('fields_second',[]); print(dt,'place %.5f %+.5f'%(r[0,0],d[0,0]),'our motion "/h %.2f %.2f'%mo,'objects within 0.25 deg:',j.get('n_second_pass',j.get('error',j.get('message')))); 
    if L: ir,idd,iv=[next(i for i,f in enumerate(F) if s in f) for s in ('Dist. from center RA','Dist. from center Dec','Visual')]; vr,vd=[next((i for i,f in enumerate(F) if s in f),None) for s in ('RA rate','Dec. rate')]; L.sort(key=lambda v:np.hypot(float(v[ir].replace("E","e")),float(v[idd].replace("E","e")))); [print('   ',v) for v in L[:4]]; slow=[v for v in L if vr is not None and np.hypot(float(v[vr]),float(v[vd]))<20]; print('    fields',F if dt.startswith('2009') else '','slower than 20 "/h:',slow)
