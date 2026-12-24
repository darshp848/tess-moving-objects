"""Known objects (SkyBoT) near the place on the nights with a share above 1.6; one request at a time. An unanswered request is written as 'no answer'."""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/tess-moving-objects/results/archive/check_css')
from round4 import *; from round3 import _g0
D={}
for o in ("a13","a5"):
    Z=json.load(open(OUT+f"round4_{o}.json"))
    for k,v in sorted(Z.items()):
        if v.get("ratio",0)<1.6: continue
        D[f"{o}:{k}"]="no answer"
        for t in range(4):
            try: q=_g0("https://ssp.imcce.fr/webservices/skybot/api/conesearch.php",params={"-ep":f"{v['jd_mean']:.6f}","-ra":f"{v['place'][0]:.5f}","-dec":f"{v['place'][1]:.5f}","-rd":0.3,"-mime":"text","-output":"basic","-observer":"G96"},timeout=60)
            except Exception as e: print("  ",repr(e)[:90],flush=True); time.sleep(2); continue
            if q.status_code==204: D[f"{o}:{k}"]="answered: nothing within 0.3 deg"; break
            if "Flag: 1" in q.text or "Flag: 0" in q.text:
                L=[]
                for l in q.text.split("\n"):
                    w=[x.strip() for x in l.split("|")]
                    if not l.startswith("#") and len(w)>8: L.append([w[1],float(w[5]),float(w[7])])
                D[f"{o}:{k}"]=dict(radius_arcsec=1080,name_V_distance_arcsec=sorted(L,key=lambda x:x[2])[:3]); break
            time.sleep(2)
        print(o,k,D[f"{o}:{k}"],flush=True); json.dump(D,open(OUT+"round4_known_near.json","w"),indent=1)
