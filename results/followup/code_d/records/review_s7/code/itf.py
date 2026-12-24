"""MPC isolated tracklets near my ephemeris. Own parser of the 80-column lines."""
import gzip,numpy as np; from astropy.time import Time
E=np.load('/home/user/data/fu/review_s7/eph_geo.npy'); n=0; box=0; out=[]; yrs={}
with gzip.open('/home/user/data/mpc/itf.txt.gz','rt',errors='replace') as f:
    for l in f:
        if len(l)<56: continue
        n+=1
        try:
            rh=int(l[32:34]); 
            if rh<7 or rh>8: continue          # RA 105 to 135 deg
            ra=15*(rh+int(l[35:37])/60+float(l[38:44])/3600); sg=-1 if l[44]=='-' else 1; de=sg*(int(l[45:47])+int(l[48:50])/60+float(l[51:56])/3600)
            if not (109<ra<136 and -4<de<8.5): continue
            y,mo,d=int(l[15:19]),int(l[20:22]),float(l[23:32]); 
        except ValueError: continue
        box+=1; mjd=Time(f'{y}-{mo:02d}-01').mjd+d-1
        if mjd<E[0,0] or mjd>E[-1,0]: continue
        yrs[y]=yrs.get(y,0)+1
        r0=np.interp(mjd,E[:,0],E[:,1]); d0=np.interp(mjd,E[:,0],E[:,2]); s=np.hypot((ra-r0)*np.cos(np.radians(d0)),de-d0)*3600
        if s<600: out.append((s,l.rstrip()))
print('ITF lines read',n,'in the sky box',box,'inside 2012-2027 by year',dict(sorted(yrs.items())))
out.sort(); print('within 600":',len(out),' within 120":',sum(o[0]<120 for o in out),' within 30":',sum(o[0]<30 for o in out))
for s,l in out[:12]: print('  %.0f"  %s'%(s,l))
