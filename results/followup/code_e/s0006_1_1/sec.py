import json,numpy as np,cloud as c,datetime
from search import known,orbit
S,h=c.load('m1',n=5000); T=known.mids(); B=[]
for s in (5,7,32,33,34,43,44,45,71,72,87,88):
    if s not in T: continue
    try: ob=known.tess(s); m=T[s]-2457000; O=orbit.Orbits(S['bary'],S['jd'],min(S['jd'].min(),m+2457000)-3,max(S['jd'].max(),m+2457000)+15); r,d=known.unit2sky(O.seen(m+2457000,ob(m))[0])
    except Exception as e: print(s,str(e)[:80]); continue
    print(s,np.percentile(r,[2.5,50,97.5]).round(2),np.percentile(d,[2.5,50,97.5]).round(2),end=' ',flush=True)
    H=orbit.headers(s,ccds=(1,),log=lambda *a,**k:None); cams=[a for (a,_),q in H.items() if (np.hypot((r-q['header']['CRVAL1']+180)%360-180,d-q['header']['CRVAL2'])<20).mean()>.02]
    for (a,k),q in orbit.headers(s,cams=cams,ccds=(1,2,3,4),log=lambda *a,**k:None).items():
        w=known.wcs_of(q); m2=(q['t0']+q['t1'])/2; P=[np.array(known.sky2pix(w,*known.unit2sky(O.seen(m2+e+2457000,ob(m2+e))[0]))) for e in(-.5,0,.5)]; x,y=P[1]; v=P[2]-P[0]; on=np.isfinite(v).all(0)&(x>0)&(x<2047)&(y>0)&(y<2047)
        if on.mean()<.03: continue
        C=np.polyfit(x[on],y[on],2); pc=lambda b:[round(float(u),1) for u in np.percentile(b[on],[.5,50,99.5])]; b=dict(sector=s,cam=a,ccd=k,btjd=round(m2,3),share=round(float(on.mean()),3),x=pc(x),y=pc(y),y_poly_in_x=[float('%.6g'%u) for u in C],tol_px=round(float(np.percentile(abs(y[on]-np.polyval(C,x[on])),99))+4,1),vx=pc(v[0]),vy=pc(v[1])); B.append(b); print('\n   ',b,end='')
    print(flush=True); json.dump(dict(written_utc=datetime.datetime.utcnow().isoformat(timespec='seconds'),peak='s0006_1_1 fast (661.3, 1824.6) z 8.1',rule='as in predictions_e.json: z >= 6.5, inside x (0.5 to 99.5 percent), |y - poly| <= tol, vx, vy within 0.5 of the ranges, then a joint fit',boxes=B),open('/home/user/tess-moving-objects/results/followup/predictions_s0006_661.json','w'),indent=1)
