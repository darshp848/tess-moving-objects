"""Known objects near the track; bodies brighter than V 13 on S11 camera 1; whether any has a path of the same speed, also mirrored or moved by a fixed number of rows or columns (ghosts, crosstalk)."""
import sys,json,pickle; sys.path[:0]=['/home/user/tess-moving-objects/tools/d','/home/user/tess-moving-objects']
import numpy as np, known as K
from search import known as sk, followup as f, orbit
D0='/home/user/data/fu/s0011_1_2_fast_224_1538/'; h,S=pickle.load(open(D0+'orbit.pkl','rb')); q=S['best']; kk=K.Known('/home/user/data')
t=np.linspace(1599.,1622.,9); M=orbit.Model.__new__(orbit.Model); M.__dict__.update(S['frame']); ob=sk.tess(11); M.dt=t-S['t0']; M.R=ob(t)-sk.sun_state(t+2457000)[0]; d=M.sky(q['p'])[0]; U=d/np.linalg.norm(d,axis=1)[:,None]; ra,de=sk.unit2sky(U.T)
r=kk.check(dict(id='R',btjd=t.tolist(),ra=ra.tolist(),dec=de.tolist()))
print('track rate',r['rate_px'],'pa',r['pa']); [print('  ',o) for o in r['objects'][:25]]; print('itf',str(r['itf'])[:600]); print('planets',str(r['planets'])[:600])
j=kk.look(1610.34); V=kk.mag(j,np.arange(len(j)),1610.34); b=np.where(V<13)[0]
W={c:sk.wcs_of(sk.field(11,1,c)) for c in (1,2,3,4)}; px=lambda c,a,d:[np.asarray(v,float) for v in sk.sky2pix(W[c],a,d)]
P=[px(2,*[np.atleast_1d(v) for v in (ra[k],de[k])]) for k in (2,4,6)]; v0=[float((P[2][q][0]-P[0][q][0])/(t[6]-t[2])) for q in (0,1)]; print('peak mean speed px/day',np.round(v0,2))
for i in b:
    X=[kk.look(tt,np.array([i]))[0,:3] for tt in (t[2],t[4],t[6])]
    sep=np.degrees(np.arccos(np.clip(X[1]@U[4],-1,1)))
    if sep>36: continue
    for c in W:
        a=[sk.unit2sky(x) for x in X]; p=[px(c,np.array([z[0]]),np.array([z[1]])) for z in a]; x,y=[float(v[0]) for v in p[1]]
        if -100<x<2150 and -100<y<2150: print('cam 1 CCD',c,kk.z['name'][i],'V',round(float(V[i]),1),'x y',round(x),round(y),'speed',[round(float((p[2][q][0]-p[0][q][0])/(t[6]-t[2])),2) for q in (0,1)],'column within a 512 port',round(x%512),'peak',round(224%512))
