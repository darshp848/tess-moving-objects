import sys, json, subprocess, numpy as np
sys.path.insert(0, sys.argv[1]+'/code')
from orbit import *
from astropy.coordinates import Angle
G=json.load(open(sys.argv[1]+'/orbit_ground_only.json')); A=json.load(open('/home/user/tess-moving-objects/identity2/results/A13_orbit_final.json'))
dates=['2019-12-01','2021-02-01','2023-01-15','2025-01-15','2026-03-15','2026-11-20','2026-12-20']
xs=np.array(G['state']); xa=np.array(A['state'])
jds=[Time(d+' 06:00:00',scale='utc').tdb.jd for d in dates]
fg=propagate(xs,G['epoch'],jds); fa=propagate(xa,A['epoch'],jds)
for d,jd in zip(dates,jds):
    o=earth(jd); ra,dec,dist=radec(fg,jd,o); ra2,dec2,_=radec(fa,jd,o)
    sep=np.hypot((ra-ra2)*np.cos(np.radians(dec)),dec-dec2)*3600
    ras=Angle(ra2*u.deg).to_string(unit=u.hour,sep='-',precision=2,pad=True); des=Angle(dec2*u.deg).to_string(sep='-',precision=1,pad=True)
    print(d,f'author-orbit place RA {ra2:.4f} Dec {dec2:.4f}; my ground-only orbit differs by {sep:.1f}"; geocentric dist {dist:.2f} au',flush=True)
    for cls in ['TNO','CEN']:
        url=f'https://ssd-api.jpl.nasa.gov/sb_ident.api?mpc-code=500&obs-time={d}_06:00:00&fov-ra-center={ras}&fov-dec-center={des}&fov-ra-hwidth=0.25&fov-dec-hwidth=0.25&two-pass=true&mag-required=false&req-elem=false&sb-kind=a&sb-class={cls}'
        r=subprocess.run(['curl','-sS','--max-time','200','-A','research-client',url],capture_output=True,text=True)
        try:
            j=json.loads(r.stdout); d1=j.get('data_first_pass',[])
            def nd(q):
                try: return float(q[5])
                except: return 9e9
            near=sorted(d1,key=nd)[:3]
            print('   ',cls,'first pass',j.get('n_first_pass'),'inside 0.25 deg:',j.get('n_second_pass'),j.get('data_second_pass',[]),'nearest:',[(q[0],q[5],'err',q[9]) for q in near],flush=True)
            open(sys.argv[1]+f'/sb/ep_{d}_{cls}.json','w').write(r.stdout)
        except Exception as ex: print('   ',cls,'ERR',r.stdout[:200],r.stderr[:200])
