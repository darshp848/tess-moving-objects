from env import *
h,S=pickle.load(open(SC/'orbit.pkl','rb'))
for sec in ([10,11,12],[37,38,39],[64,65,66],[91,92,93]):
    try: rows=orbit.predict(S,sectors=sec,V=20.8,log=lambda *a,**k:None)
    except Exception as e: print(sec,'failed',type(e).__name__,str(e)[:100]); continue
    for r in rows: print({k:r[k] for k in ('sector','cam','ccd','btjd','frac','x','y','rate','V','len_px','wid_px','ra','dec')},flush=True)
