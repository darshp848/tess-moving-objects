from pr5 import *
import archives as A
f=load('free_8'); nm=sys.argv[1].split(','); TT_=[t for t in T if t[0] in nm]; P,_=where(f,[t[1] for t in TT_],[l.site]*len(TT_))
for t,(ra,de) in zip(TT_,P):
    try: a,w,zp=A.cut_datalab(dict(ra=float(ra[0]),dec=float(de[0]),image=t[0]),420); print(t[0],a.shape,zp,np.nanmedian(a),flush=True); np.savez(D11+'dl_'+t[0]+'.npz',a=a.astype('f4'),hdr=w.to_header_string(),zp=zp or 0)
    except Exception as e: print(t[0],type(e).__name__,str(e)[:200],flush=True)
