"""Zero point of the grid pictures with the same star-shape fit on Gaia stars; region counts without bright-star edges; writes measured_V.json.
usage: v_final.py DIR 0 0 0 0 out.json"""
import sys,json,datetime,numpy as np; import v_measure as M   # DIR and start values come from sys.argv
from v_measure import *
Z=[];Wd=[]; base=dm
for w,n,g in zip(gw,gn,G):
    if not 15<g<18.5 or max(abs(w),abs(n))>330 or (np.hypot(gw-w,gn-n)<14).sum()!=1: continue
    i,j=int(round(w)),int(round(n)); c=base[j+H-R:j+H+R+1,i+H-R:i+H+R+1]; best=None; rr=np.hypot(xx-(w-i),yy-(n-j))<9
    r=minimize(lambda q:((c-q[2]*1e3*P(q[0],q[1]))[rr]**2).sum(),[w-i,n-j,10**(-.4*(g-27.7))/1e3],method="Nelder-Mead",options=dict(maxfev=200)); Z.append(g+2.5*np.log10(r.x[2]*1e3)); 
    k=[((c-(c*P(*r.x[:2],v))[rr].sum()/(P(*r.x[:2],v)[rr]**2).sum()*P(*r.x[:2],v))[rr]**2).sum() for v in np.arange(.7,1.5,.05)]; Wd.append(.7+.05*int(np.argmin(k)))
Z=np.array(Z); zp=float(np.median(Z)); sc=float(1.4826*np.median(abs(Z-zp))); print("grid zero point %.3f scatter %.3f stars %d"%(zp,sc,len(Z)),"star widths",np.percentile(Wd,[5,50,95]))
m=json.load(open(D+"/meas.json")); m["G"]=round(m["G"]-27+zp,2); m["G_err"]=round(float(np.hypot(m["G_err"],sc/np.sqrt(len(Z)))),2); m["zero_point"]=dict(grid=round(zp,3),scatter=round(sc,3),stars=len(Z)); m["width_stars"]=[round(float(v),2) for v in np.percentile(Wd,[5,50,95])]
S=json.load(open(D+"/search.json")); BR=[(w,n) for w,n,g in zip(gw,gn,G) if g<13]; far=lambda p:all(np.hypot(p[1]-w,p[2]-n)>45 for w,n in BR)
m["search"]={k:dict(in_place=S[k]["peaks_place"],regions=S[k]["regions"],regions_max_all=S[k]["regions_max"][:3],strongest_away_from_stars_brighter_than_G13=[p for p in S[k]["peaks_field"] if far(p) and np.hypot(p[1]-m["xy"][0],p[2]-m["xy"][1])>15][:4]) for k in S if k!="T0"}
m.update(images="48 x 60 s, I52, 2022-01-05, unfiltered",motions_searched="8 to 18 arcsec/h west (or as named), 0 to 9 north, step 1",known="SkyBoT and JPL small-body identification asked 2026-12-25 for 07:36 UTC, 7 arcmin round the place: five to six known objects, all moving 28 to 61 arcsec/h; none within 4 arcmin of the place",time_check="MJD = TIME-OBS + 30.0 s in all 48 headers (middle of the 60 s); picture file closed 35.1 s later",locked_utc=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),status="Second program, measured blind from a rough place and motion range. No astronomer has checked it.")
json.dump(m,open(sys.argv[-1],"w"),indent=1); print(json.dumps(m))
