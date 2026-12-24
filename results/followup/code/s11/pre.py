import ap; ap.MK=(1.,1.25)
from mf import *
import requests
from astropy.time import Time
# catalogue only, no pixels: is the July place free of stars? known asteroids for the control
for orb in ('orbit_g3','orbit_L1'):
    S=pickle.load(open(SC/f'{orb}.pkl','rb'))[1]; C=f.Cloud(S,1200,-360,20,h=4.)
    for m in (Time('2018-07-13T00:49:47.891').mjd+15/86400,Time('2018-07-13T00:50:44.721').mjd+15/86400):
        ra,de,L,W_=C.middle(m,'decam'); E,N=f.offsets(C.at(m,'decam'),ra,de); T=cat(ra,de); c=np.cos(np.radians(de)); x=(T[:,0]-ra)*c*3600; y=(T[:,1]-de)*3600; mm=22.5-2.5*np.log10(np.maximum(T[:,2:6].max(1),1e-3)); k=mm<24; r=np.minimum(60,1.2+np.maximum(0,21.8-mm[k])**1.25); d=np.hypot(E[:,None]-x[k],N[:,None]-y[k]); print(orb,round(m,6),round(ra,5),round(de,5),'region',round(L*60,1),round(W_*60,1),'orbits under a star mask',round(float((d<r).any(1).mean()),2),'| near:',[(round(a,1),round(b,1),round(q,1)) for a,b,q in zip(x[k],y[k],mm[k]) if np.hypot(a,b)<15][:8])
j=requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api',params={'mpc-code':'807','obs-time':'2018-07-13_00:50:03','fov-ra-center':'14-19-48.7','fov-dec-center':'M28-04-03','fov-ra-hwidth':'0.35','fov-dec-hwidth':'0.35','vmag-lim':'21.5','mag-required':'true','two-pass':'true','suppress-first-pass':'true'},timeout=200).json(); print('known V<21.5 within 0.35 deg',j.get('n_second_pass'),j.get('error'))
