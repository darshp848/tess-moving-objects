"""After the lock: my places minus the first program's places (arcsec) and mid times (s)."""
import json,numpy as np
B="/home/user/tess-moving-objects/open/"; out=[]
E7=[[58549.0861505,137.637467,-7.969935,.15,"text of C17.md"]]
for o,f,g in(("P","measured.json","C17_obs4"),("Q","measured.json","C76_obs3"),("T","measured_T.json","C73_obs3")):
    L=json.load(open(B+f"pred/{g}.json"))+(E7 if o=="P" else [])
    for m in json.load(open(B+"second/"+f))["measurements"]:
        if m["object"]!=o or "ra" not in m: continue
        q=[l for l in L if abs(l[0]-m["mid_mjd_utc"])<.0008]
        if not q: print(o,m["name"],"no place in the first program's files read"); continue
        l=q[0]; dr=(m["ra"]-l[1])*3600*np.cos(np.radians(m["dec"])); dd=(m["dec"]-l[2])*3600; s=[np.hypot(e,l[3]) for e in m["err_as"]]
        print(o,m["name"],m["band"],"dRA %+.2f dDec %+.2f"%(dr,dd),"sum %.2f"%np.hypot(dr,dd),"in sigma %.1f %.1f"%(dr/s[0],dd/s[1]),"dt %.0f s"%((m["mid_mjd_utc"]-l[0])*86400)); out.append((dr,dd))
print("rms",np.sqrt(np.mean(np.array(out)**2,0)),"mean",np.mean(out,0),len(out))
