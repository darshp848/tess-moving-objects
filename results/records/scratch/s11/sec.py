from env import *
h,S=pickle.load(open(SC/'orbit_g3.pkl','rb'))
for sec in ([9,10,11,12,13],[36,37,38,39],[63,64,65,66],[90,91,92,93,94]):
    try:
        for r in orbit.predict(S,sectors=sec,V=20.8,log=lambda *a,**k:None): print({k:r[k] for k in ('sector','cam','ccd','btjd','frac','frac_any','x','y','rate','V','len_px','wid_px','ra','dec')},flush=True)
    except Exception as e: print(sec,'failed',type(e).__name__,str(e)[:100],flush=True)
