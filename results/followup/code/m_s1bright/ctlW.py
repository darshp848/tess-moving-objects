"""CONTROL, whole field: known asteroids from JPL (W84) within 0.9 deg of the image centre, V < 21.8; the DR10 chip each falls on; our source list there; the same place on one other night."""
import requests,json,sys,gc; from orb import *; import dlook,det,dec; from astropy.time import Time
from g13s import snat
im,ra0,de0,mj=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]); nmax=int(sys.argv[5]); f=lambda x:f"{int(x):02d}-{int((x%1)*60):02d}-{((x*60)%1)*60:05.2f}"
q={'sb-kind':'a','mpc-code':'W84','obs-time':Time(mj,format='mjd').strftime('%Y-%m-%d_%H:%M:%S'),'fov-ra-center':f(ra0/15),'fov-dec-center':'M'+f(abs(de0)),'fov-ra-hwidth':f'{.9/np.cos(np.radians(de0)):.4f}','fov-dec-hwidth':'0.9','two-pass':'true','suppress-first-pass':'true','req-elem':'false','vmag-lim':'21.8'}
j=requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api',params=q,timeout=(10,280),headers={'User-Agent':'python-requests'}).json(); rows=j.get('data_second_pass') or []; print(im,'known asteroids in the box:',len(rows),j.get('fields_second','') if rows else j,flush=True); n=0
for x in rows:
    try: hh=[float(v) for v in x[1].replace("'",':').replace('"','').split(':')]; dd=[abs(float(v)) for v in x[2].replace("'",' ').replace('"','').split()]; ra=15*(hh[0]+hh[1]/60+hh[2]/3600); de=-(dd[0]+dd[1]/60+dd[2]/3600)
    except Exception: print('  ',x); continue
    A=dec.exps(ra,de); ch=[c for c,e in A if e==im]
    if not ch: print('  ',x[0],'V',x[6],'on no chip',flush=True); continue
    if n>=nmax: print('  ',x[0],'V',x[6],'on',ch[0],'not opened'); continue
    n+=1; dlook.CAT.clear(); gc.collect(); k=dlook.cat(ch[0],5.); P=k['P']; e,m=det.off(np.array([p['ra'] for p in P]),np.array([p['dec'] for p in P]),ra,de); i=np.hypot(e,m).argmin(); a,b,s=P[i]['ra'],P[i]['dec'],P[i]['sn']; o=[(c,e_) for c,e_ in A if e_[4:10]!=im[4:10]][:1]; v=None
    if o: dlook.CAT.clear(); del k; gc.collect(); v=float(snat(dlook.cat(o[0][0]),a,b,1.)[0])
    print('  ',x[0],'V',x[6],'rates',x[7:9],ch[0],'nearest source E %.2f N %.2f arcsec, S/N %.0f'%(e[i],m[i],s),'| same place on',o[0][1] if o else '-',v,flush=True)
