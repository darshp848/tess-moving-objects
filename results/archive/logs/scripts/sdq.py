import sys; sys.path.insert(0,'.'); import sq
for t in ("select p.mode,p.run,p.camcol,p.field,count(*) as n,min(f.mjd_r) as mjd from PhotoObjAll p join fGetNearbyObjAllEq(327.56771,23.59859,0.5) n on p.objID=n.objID join Field f on p.fieldID=f.fieldID group by p.mode,p.run,p.camcol,p.field",
 "select p.mode,p.run,p.type,p.g,p.r,p.i,p.ra,p.dec,n.distance*60 as d from PhotoObjAll p join fGetNearbyObjAllEq(327.56771,23.59859,0.12) n on p.objID=n.objID",
 "select p.mode,p.run,p.type,p.g,p.r,p.i,p.ra,p.dec,n.distance*60 as d from PhotoObjAll p join fGetNearbyObjAllEq(327.61895,24.28295,0.12) n on p.objID=n.objID"):
    try: print(sq.q(t))
    except Exception as e: print('ERR',e)
