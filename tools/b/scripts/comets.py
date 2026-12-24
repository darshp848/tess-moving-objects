import json,sys,math,numpy as np; sys.path.insert(0,'tools/b')
from archives import *
J=json.load(open('/home/user/tess_cache/D/jpl/comets.json'));F={k:i for i,k in enumerate(J['fields'])}
ts=[58354.3,58367.32,58380.3]; ob=earth(np.array(ts))[0]; ra0,de0=353.2589,-17.7505
def pos(q,e,i,om,w,tp,t):
    # two-body, any eccentricity
    dt=t-tp
    if abs(e-1)<1e-6 or e>=.98:
        lo,hi=-math.pi*.9999,math.pi*.9999
        # universal: solve by integrating true anomaly via bisection using time-of-flight for near-parabolic (parabolic approx if e~1)
        W=3*math.sqrt(GM/(2*q**3))*dt/1.0; Y=np.cbrt(W/2+math.sqrt(W*W/4+1)); s=Y-1/Y; nu=2*math.atan(s); r=q*(1+s*s)
    else:
        a=q/(1-e); M=math.sqrt(GM/a**3)*dt; M=(M+math.pi)%(2*math.pi)-math.pi; E=M+e*math.sin(M)
        for _ in range(100): E-=(E-e*math.sin(E)-M)/(1-e*math.cos(E))
        nu=2*math.atan2(math.sqrt(1+e)*math.sin(E/2),math.sqrt(1-e)*math.cos(E/2)); r=a*(1-e*math.cos(E))
    u=nu+w; x=np.array([math.cos(om)*math.cos(u)-math.sin(om)*math.sin(u)*math.cos(i),math.sin(om)*math.cos(u)+math.cos(om)*math.sin(u)*math.cos(i),math.sin(u)*math.sin(i)])*r
    return x@ROT,r
out=[]
for c in J['data']:
    try: q,e,i,om,w,tp=[float(c[F[k]]) for k in('q','e','i','om','w','tp')]
    except (TypeError,ValueError): continue
    if e>1.01: e=1.0
    p,r=pos(q,e,*map(math.radians,(i,om,w)),tp-2400000.5,ts[1])
    d=p-ob[1]; D=np.linalg.norm(d); ra=math.degrees(math.atan2(d[1],d[0]))%360; de=math.degrees(math.asin(d[2]/D)); s=math.hypot(((ra-ra0+180)%360-180)*math.cos(math.radians(de0)),de-de0)
    if s<6 and 3<r<14: out.append((round(s,2),c[F['full_name']].strip(),round(r,2),round(ra,2),round(de,2),c[F['M1']],c[F['first_obs']],c[F['last_obs']]))
for o in sorted(out): print(*o)
