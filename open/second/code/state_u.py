"""Places of U against the orbit state given by the first program. usage: state_u.py de440s.bsp measured_U.json"""
import sys,json; from orbit import *
s=np.array([-14.320400584613,9.987844567975,-3.868943734972,-0.003239694945,-0.003787419943,0.002802563540]); t0=2459267.384665
M=[m for m in json.load(open(sys.argv[2]))["measurements"] if "ra" in m]; o=[observer(m["mid_mjd_utc"]) for m in M]; f=prop(s,t0,np.array([q[0] for q in o]))
for m,(t,x) in zip(M,o):
    lt=0
    for _ in range(4): d=f(t-lt)[:3]-x; lt=np.linalg.norm(d)/CL
    ra,de=np.degrees(np.arctan2(d[1],d[0]))%360,np.degrees(np.arcsin(d[2]/np.linalg.norm(d))); print(m["name"],"measured minus state RA %+.2f Dec %+.2f"%((m["ra"]-ra)*3600*np.cos(np.radians(de)),(m["dec"]-de)*3600),"err",m["err_as"],"r %.2f"%np.linalg.norm(f(t)[:3]-P("sun",t)))
