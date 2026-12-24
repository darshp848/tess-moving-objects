import sys, json, numpy as np, lite, third, link_all as A
from lite import link
from search import orbit
t=[third.track('s0013_1_2','slow',73,1988),third.track('s0027_1_1','slow',120,2026),third.track('s0067_1_4','slow',529,1565)]
q=link.fit(t); 
class Q: pass
D=link.Data(sorted(t,key=lambda t:t['line']['start'])); _,D2,P=third.cloud(t,400); X=[];V=[];k=int(round(D2.t0-link.PT[0]))
for p in P: u=p[0]*D2.F[0]+p[1]*D2.F[1]+D2.F[2]; X.append(D2.o0+u/p[4]-link.PP[k,0]); V.append((p[2]*D2.F[0]+p[3]*D2.F[1]+p[5]*u)/p[4]-(link.PP[k+1,0]-link.PP[k-1,0])/2)
E=orbit.elements(np.array(X),np.array(V)); print('epoch',D2.t0,{k:(round(float(v[0]),3),np.percentile(v[1:],[2.5,97.5]).round(3).tolist()) for k,v in E.items()})
pole=lambda i,n: np.array([np.sin(np.radians(i))*np.sin(np.radians(n)),-np.sin(np.radians(i))*np.cos(np.radians(n)),np.cos(np.radians(i))]); J=json.load(open(sys.argv[1])); f=J['fields']; me=pole(E['i'][0],E['node'][0])
R=sorted([(float(np.degrees(np.arccos(min(1,me@pole(float(r['i']),float(r['om'])))))),r) for r in (dict(zip(f,r)) for r in J['data']) if r['i'] and r['om']],key=lambda r:r[0])
for d,r in R[:12]: print(f'{d:.2f} deg',{k:r[k] for k in ('full_name','a','e','i','q','om','w','ma','H','condition_code','data_arc')})
