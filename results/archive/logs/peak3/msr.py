import sys; sys.path.insert(0,'/home/user/tess-moving-objects/results/archive/peak3')
import ps1night,night,meas,numpy as np
for n,k in (('2012-03-14',3),('2010-02-21',0)):
    im=ps1night.load(n)[k]; night.prepare(dict(im,scale=.25),.25); im2=dict(im,scale=.25); night.prepare(im2,.25); st=night.stack([im2]); c,s=night.noise(st); p=night.peak(st,im2['C'],0,0,c,s); r,d=night.tan(*im2['place'],p['E'],p['N']); print('night.py',im['name'],round(float(r),6),round(float(d),6),p['sn'])
    try: m=meas.measure(im['a'],im['bad'],im['w'],im2['sg']*2.355,*im2['place'],im['jd'],im['filt']); print('meas.py ',{q:(np.round(v,6).tolist() if not isinstance(v,(str,dict,type(None))) else v) for q,v in m.items() if q in('ra','dec','snr','mag','mag_err','cen_err','tie_err','sig','n_gaia','rms_gaia','zp')}); print('  meas - night E %.3f N %.3f'%((m['ra']-r)*3600*np.cos(np.radians(d)),(m['dec']-d)*3600))
    except Exception as e: import traceback; traceback.print_exc()
