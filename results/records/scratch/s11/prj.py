from env import *
from search import followup as f
h,S=pickle.load(open(SC/'orbit_h.pkl','rb')); C=f.Cloud(S,2000,-3500,2860,h=4.); J={'190227_092325':0,'190215_074213':0}
L=[('DECam 190215 g',58529.3215),('DECam 190227 i',58541.3918),('VST 190313 r',58555.39218),('VST 190317 g',58559.371),('VST 190318 g',58560.38992),('VST 190408 u',58581.3477),('SkyMapper 190624 g',58658.4387),('DECam 190715 z',58679.082),('DECam 190715 z2',58679.0833),('DECam 190814 z',58709.0148)]
for n,m in L:
    s='decam' if 'DECam' in n else None; ra,de,A,B=C.middle(m,s); print(n,round(ra,5),round(de,5),'region arcsec',round(A*60,1),round(B*60,1),flush=True)
print('later/earlier'); mj0=C.T0-2400000.5
for y,m in ((2010.4,55340),(2012.4,56070),(2014.4,56800),(2015.4,57160),(2016.4,57530),(2017.3,57860),(2018.3,58225),(2021.3,59320),(2022.4,59720),(2023.4,60085),(2024.4,60450),(2025.4,60815),(2026.4,61180),(2027.0,61398)):
    U=C.at(m); ra,de,A,B=C.middle(m); jd=m+2400000.5; ob=(known.eph()[0,3].compute(jd)+known.eph()[3,399].compute(jd))/known.AU; _,d,r=C.O.seen(jd,ob); print(y,round(ra,3),round(de,3),'region arcmin',round(A,2),round(B,2),'r',round(float(np.median(r)),2),'d',round(float(np.median(d)),2))
