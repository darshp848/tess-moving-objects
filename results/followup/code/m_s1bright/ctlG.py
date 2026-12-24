"""CONTROL: known asteroids from JPL (seen from W84) on the chips of three nights; are they in our source list at the place JPL gives?"""
import requests,json,sys; from orb import *; import dlook,det,dec; from astropy.time import Time
R={r['image']:r for r in json.load(open(D+'out/cenF.json'))}
for im in sys.argv[1:]:
    r=R[im]; a,w,h=dec.load(r['chip']); H,W=a.shape; c=[float(v) for v in w.all_pix2world(W/2,H/2,0)]; co=w.calc_footprint(axes=(W,H)); f=lambda x:f"{int(x):02d}-{int((x%1)*60):02d}-{((x*60)%1)*60:05.2f}"; cd=np.cos(np.radians(c[1])); hx=max(abs(co[:,0]-c[0])); hy=max(abs(co[:,1]-c[1]))
    q={'sb-kind':'a','mpc-code':'W84','obs-time':Time(r['mjd'],format='mjd').strftime('%Y-%m-%d_%H:%M:%S'),'fov-ra-center':f(c[0]/15),'fov-dec-center':'M'+f(abs(c[1])),'fov-ra-hwidth':f'{hx:.4f}','fov-dec-hwidth':f'{hy:.4f}','two-pass':'true','suppress-first-pass':'true','req-elem':'false','vmag-lim':'22'}
    try: j=requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api',params=q,timeout=(10,280),headers={'User-Agent':'python-requests'}).json()
    except Exception as e: print(im,'JPL failed',type(e).__name__,flush=True); continue
    rows=j.get('data_second_pass') or []; print(im,r['band'],'known asteroids V < 22 in the box:',len(rows),j.get('fields_second','') if rows else j.get('message',''),flush=True)
    dlook.CAT.clear(); k=dlook.cat(r['chip'],5.); P=k['P']; pr=np.array([p['ra'] for p in P]); pd=np.array([p['dec'] for p in P])
    for x in rows:
        try: s=x[1].replace("'",':').replace('"',''); t=x[2].replace("'",' ').replace('"',''); hh=[float(v) for v in s.split(':')]; dd=[abs(float(v)) for v in t.split()]; ra=15*(hh[0]+hh[1]/60+hh[2]/3600); de=-(dd[0]+dd[1]/60+dd[2]/3600)
        except Exception: print('  ',x); continue
        X,Y=[float(v) for v in w.all_world2pix(ra,de,0)]; on=10<X<W-10 and 10<Y<H-10; e,n=det.off(pr,pd,ra,de); i=np.hypot(e,n).argmin(); print('  ',x[0],'V',x[6] if len(x)>6 else '','on chip' if on else 'off chip','nearest source E %.2f N %.2f arcsec, S/N %.0f'%(e[i],n[i],P[i]['sn']) if on else '',flush=True)
