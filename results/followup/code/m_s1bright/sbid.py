"""JPL sb_ident around the predicted place. sbid.py CLOUD HALF_ARCMIN MJD..."""
import sys,requests; from orb import *; from astropy.time import Time
X=np.load(sys.argv[1])['X'][:300]; hw=float(sys.argv[2])/60
for mj in map(float,sys.argv[3:]):
    a,d=sky(X[:1],[mj],'geo'); a2,d2=sky(X[:1],[mj+1],'geo'); a,d=a[0,0],d[0,0]; hx=hw/np.cos(np.radians(d)); h=int(a/15); m=(a/15-h)*60; f=lambda x:f"{int(x):02d}-{int((x%1)*60):02d}-{((x*60)%1)*60:05.2f}"
    s='M' if d<0 else ''; q={'sb-kind':'a','mpc-code':'500','obs-time':Time(mj,format='mjd').strftime('%Y-%m-%d_%H:%M:%S'),'fov-ra-center':f(a/15),'fov-dec-center':s+f(abs(d)),'fov-ra-hwidth':f'{hx:.4f}','fov-dec-hwidth':f'{hw:.4f}','two-pass':'true','suppress-first-pass':'true','req-elem':'false','vmag-lim':'22.5'}
    print(mj,q['obs-time'],round(a,4),round(d,4),'motion arcsec/h %.2f %.2f'%((a2[0,0]-a)*np.cos(np.radians(d))*150,(d2[0,0]-d)*150))
    for kind in ('a','c'):
        q['sb-kind']=kind
        if kind=='c': q.pop('vmag-lim',None)
        try: r=requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api',params=q,timeout=(10,280),headers={'User-Agent':'python-requests'}); j=r.json()
        except Exception as e: print('  failed',type(e).__name__); continue
        k='data_second_pass'; print('  ',kind,r.status_code,j.get('n_second_pass'),j.get('n_first_pass'),j.get('message','') or j.get('warning','')); 
        if j.get(k): print('   ',j['fields_second']); [print('   ',x) for x in j[k][:15]]
