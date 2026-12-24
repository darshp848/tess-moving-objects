"""Known objects (SkyBoT) near the predicted place. An empty or failed answer is recorded as 'no answer', not as 'nothing there'."""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/tess-moving-objects/results/archive/check_css')
from chk import *
p=OUT+"known_near.json"; D={}
for a in sys.argv[1:]:
    o,n=a.split(":"); im=nights(o)[n]["ims"][1]; D[a]="no answer"
    for t in range(2):
        try: r=S.get("https://ssp.imcce.fr/webservices/skybot/api/conesearch.php",params={"-ep":f"{im['jd_mid']:.6f}","-ra":f"{im['ra']:.5f}","-dec":f"{im['dec']:.5f}","-rd":0.15,"-mime":"text","-output":"basic","-loc":"G96","-from":"python"},timeout=25).text
        except Exception: continue
        if "Flag: 1" in r or "Flag: 0" in r:
            L=[]
            for l in r.split("\n"):
                w=[x.strip() for x in l.split("|")]
                if not l.startswith("#") and len(w)>8: L.append([w[1],float(w[5]),float(w[7])])
            D[a]=dict(radius_arcsec=540,name_V_distance_arcsec=sorted(L,key=lambda v:v[2])[:4],flag=r.split("\n")[0]); break
    print(a,D[a],flush=True); json.dump(D,open(p,"w"),indent=1)
