"""Known objects near the Bok places: SkyBoT, station V00. No valid flag = no answer.
An empty answer (code 204) comes when nothing lies in the circle; the circle is then widened until objects appear, which gives the distance of the nearest one."""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/tess-moving-objects/results/archive/check_css')
from chk import *
p=OUT+"known_near_round2.json"; D=json.load(open(p)) if os.path.exists(p) else {}
for a in sys.argv[1:]:
    o,n,ob,src=a.split(":"); L=[i for i in json.load(open(REPO+f"{o}_catch.json"))["images"] if i["source"]==src and Time(i["jd_mid"],format="jd").iso[:10]==n]; im=L[1]; D[f"{o}:{n}"]="no answer"
    for rd in (.15,.4,.8):
        try: r=S.get("https://ssp.imcce.fr/webservices/skybot/api/conesearch.php",params={"-ep":f"{im['jd_mid']:.6f}","-ra":f"{im['ra']:.5f}","-dec":f"{im['dec']:.5f}","-rd":rd,"-mime":"text","-output":"basic","-observer":ob,"-from":"python"},timeout=30); code=r.status_code; r=r.text
        except Exception: continue
        if "Flag: 1" in r or "Flag: 0" in r:
            M=[]
            for l in r.split("\n"):
                w=[x.strip() for x in l.split("|")]
                if not l.startswith("#") and len(w)>8: M.append([w[1],float(w[5]),float(w[7]),float(w[6]),w[4]])
            D[f"{o}:{n}"]=dict(station=ob,radius_arcsec=rd*3600,name_V_distance_error_class=sorted(M,key=lambda v:v[2])[:4],flag=r.split("\n")[0]); break
        time.sleep(1)
    print(a,D[f"{o}:{n}"],flush=True); json.dump(D,open(p,"w"),indent=1)
