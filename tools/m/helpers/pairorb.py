import sys, json, numpy as np
sys.argv=['x']; import third, ahead, lite
from lite import link, ephem
ts=[third.track('s0009_1_3','fast',1667.5,1818.4), third.track('s0036_1_2','fast',886.7,734.9)]
_,D,P=third.cloud(ts,200)
q=link.fit(ts); out=[]
def state(p):
    k=int(round(D.t0-link.PT[0])); sun=link.PP[k,0]; sv=(link.PP[k+1,0]-link.PP[k-1,0])/2; u=p[0]*D.F[0]+p[1]*D.F[1]+D.F[2]; x=D.o0+u/p[4]; v=(p[2]*D.F[0]+p[3]*D.F[1]+p[5]*u)/p[4]; return x,v,sun,sv
def el(x,v):
    E=np.radians(84381.448/3600); R=np.array([[1,0,0],[0,np.cos(E),np.sin(E)],[0,-np.sin(E),np.cos(E)]]); x=R@x; v=R@v; GM=link.GM; h=np.cross(x,v); r=np.linalg.norm(x); a=1/(2/r-v@v/GM); e=np.linalg.norm(np.cross(v,h)/GM-x/r); return a,e,np.degrees(np.arccos(h[2]/np.linalg.norm(h))),np.degrees(np.arctan2(h[0],-h[1]))%360
x,v,s,sv=state(np.array(q['par'])); print('t0',D.t0,'best a e i node',np.round(el(x-s,v-sv),3)); c=np.array([el(state(p)[0]-s,state(p)[1]-sv) for p in P]); print('cloud mean',c.mean(0).round(3),'sd',c.std(0).round(3))
json.dump(dict(t0=float(D.t0),x=x.tolist(),v=v.tolist(),cloud=[np.r_[state(p)[0],state(p)[1]].tolist() for p in P[:100]]),open('/home/user/mlog/pairorb.json','w'))
