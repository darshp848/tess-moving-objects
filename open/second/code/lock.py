"""Collects the measurements of the named objects into the locked file. usage: lock.py WORK out.json P,Q"""
import sys,json,datetime; from targets import T
W,f,obj=sys.argv[1:4]; M=[]
for o,n,b,c,r,d in T:
    if o not in obj.split(","): continue
    q=json.load(open(f"{W}/out/{n}.json"))
    lo,hi=(.7,1.4) if q.get("sn",0)>=8 else (q["width_planted"][0],q["width_planted"][2]) if "ra" in q else (0,0)
    ok="ra" in q and q["sn"]>=5 and q["masked_core"]==0 and lo<=q["width"]<=hi
    e=[x for x in q.get("empty",[]) if x.get("expected_sn",0)>=5]; q["empty_ok_nights"]=len({int(x["mjd"]) for x in e if x["sn"]<3.5}); q["empty_bad"]=[x for x in e if x["sn"]>=3.5]
    q["use"]=bool(ok); q["passes_point_and_empty"]=bool(ok and q["empty_ok_nights"]>=2 and not q["empty_bad"]); q["given_place"]=[r,d]; M.append(q)
json.dump(dict(locked_utc=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),status="Second program, measured blind, before any orbit was fitted. Checked by no astronomer.",place="Gaia DR3 stars of the chip, proper motion to the date, ICRS degrees; err_as = [RA*cos(Dec), Dec] in arcsec, 1 sigma",mag="point-source magnitude against Pan-STARRS DR2 stars, no colour term",measurements=M),open(f,"w"),indent=1)
for q in M: print(q["object"],q["name"],q["band"],"%.1f"%q.get("sn",0),"use",q["use"],"pass",q["passes_point_and_empty"],q["empty_ok_nights"])
