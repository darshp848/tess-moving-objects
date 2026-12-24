"""Rule 3: at the place of each position, the highest forced S/N within 1.0 arcsec on other nights, and the S/N the object would reach there."""
import A19_measure as M,numpy as np,json,glob,os,sys
from astropy.time import Time
R=[json.load(open(f'm_{a[1]}.json')) for a in M.L]; ref={'g':22.6,'r':22.15,'i':21.87,'z':21.69}; Q={}; out=[]
GA={'M':'729420-S1','J26':'815947-S18','J28':'816646-N2','J29':'817040-N27','F':'823875-S15','Y':'928666-N15'}
import pandas as pd
def frame(s,c,ra,de):
    """bright Pan-STARRS stars give shift and star shape on the extra chips"""
    p=pd.read_csv(f'cat/ps_{c}.csv').replace(-999.,np.nan); g=p.rMeanPSFMag; p=p[(g>16.5)&(g<19.5)]; x,y=s.w.all_world2pix(p.raMean.values,p.decMean.values,0,quiet=True); T=M.cKDTree(np.c_[x,y]); iso=T.query(np.c_[x,y],k=2)[0][:,1]
    k=(x>12)&(x<s.a.shape[1]-13)&(y>12)&(y<s.a.shape[0]-13); s.gx=dict(x=x[k],y=y[k],g=p.rMeanPSFMag.values[k]*0+17.5,iso=iso[k],ruwe=x[k]*0+1.,col=x[k]*0+1.)
    x0,y0=map(float,s.w.all_world2pix(ra,de,0)); s.psf(x0,y0); s.tie(x0,y0); return x0+s.c0[0],y0+s.c0[1]
for r in R:
    for c in M.OTH[r['key']]:
        p=f'oth/decam-{c}.image.fits'
        if not os.path.exists(p) or not os.path.exists(p.replace('.image.','.dq.')): print(r['image'],c,'no file'); continue
        try:
            s=M.Im(p); 
            if abs(s.t.mjd-r['mjd'])<.5: continue
            x,y=frame(s,c,r['ra'],r['dec']); b=str(s.h['FILTER'])[0]; edge=min(x,y,s.a.shape[1]-1-x,s.a.shape[0]-1-y)
            if edge<12: print(r['image'],c,'place at edge',edge); continue
            v=s.dqnear(x,y,4); nb=int(np.isin(v,M.BAD).sum()); P=s.blanks(x,y,n=150); f=np.array([s.forced(*q) for q in P]); er=1.4826*np.median(abs(f-np.median(f)))
            n=1/s.scale; g=np.arange(-4,4.01,.5); best=max(s.forced(x+a,y+d) for a in g for d in g if np.hypot(a,d)<=n)/er; cen=s.forced(x,y)/er
            z=M.psmag(s,f'cat/ps_{c}.csv',b,0); exp=None if z is None else float(10**(.4*(z['zp']-ref[b]))/er)
            o=dict(image=r['image'],chip=c,date=s.t.isot[:16],band=b,at_place=float(cen),max_1arcsec=float(best),object_would_be=exp,bad=nb,edge=float(edge)); out.append(o); print(o['image'],c,o['date'],b,'at %.1f max %.1f object would be %s bad %d edge %.0f'%(cen,best,None if exp is None else round(exp,1),nb,edge),flush=True); json.dump(out,open('others.json','w'),indent=1)
        except Exception as e: print(r['image'],c,'ERR',repr(e)[:150])
