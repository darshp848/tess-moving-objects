"""Known objects (SkyBoT) near the place on every night of the plan of round 6; one request at a time. An unanswered request is written as 'no answer'."""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/tess-moving-objects/results/archive/check_css')
from round6 import *; from round3 import _g0
D={}; I=images("peak3")
for r in json.load(open(OUT+"round6_plan_peak3.json"))["nights"]:
    k=r["night"]; jd=[i["jd_mid"] for i in I[(k,r["field"])]]; ra,de,_,_=places(r["orb"],jd); D[k]="no answer"
    for t in range(3):
        if time.strftime("%H:%M",time.gmtime())>="19:21": break
        try: q=_g0("https://ssp.imcce.fr/webservices/skybot/api/conesearch.php",params={"-ep":f"{np.mean(jd):.6f}","-ra":f"{ra.mean():.5f}","-dec":f"{de.mean():.5f}","-rd":0.2,"-mime":"text","-output":"basic","-observer":"G96"},timeout=45)
        except Exception as e: print("  ",repr(e)[:80],flush=True); time.sleep(2); continue
        if q.status_code==204: D[k]="answered: nothing within 720 arcsec"; break
        if "Flag: 1" in q.text or "Flag: 0" in q.text:
            L=[]
            for l in q.text.split("\n"):
                w=[x.strip() for x in l.split("|")]
                if not l.startswith("#") and len(w)>8: L.append([w[1],float(w[5]),float(w[7])])
            D[k]=dict(radius_arcsec=720,name_V_distance_arcsec=sorted(L,key=lambda x:x[2])[:3]); break
        time.sleep(2)
    print(k,D[k],flush=True); json.dump(D,open(OUT+"round6_known_near.json","w"),indent=1)
