import json, time, numpy as np, types
from three import joint3 as J
from three.plant import Chip, FIELDS
A = J.Sector(FIELDS[0])
class Fake: pass
S=[A]
for f in FIELDS[1:]:
    s=Fake(); s.f=f; s.chip=Chip(f); s.tn=np.linspace(s.chip.t[0],s.chip.t[-1],J.NN); s.tref=s.chip.tref; x=s.tn-s.tn.mean(); s.vfit=x/(x@x); s.mid=J.CubicSpline(s.tn,np.eye(J.NN))(s.tref); S.append(s)
R=json.load(open('data/s0019_1_4/summary.json'))['fwd']
for h in R:
    if h['good'] and h['z']>6: print(round(h['z'],2),round(h['x']),round(h['y']),round(h['delta']),h.get('known'))
for x,y in ((72,1900),(386,1734)):
    h=min(R,key=lambda h:np.hypot(h['x']-x,h['y']-y)); t=time.time(); T=J.table(S,h); print('table',time.time()-t, h['x'],h['y'],h['z'],h.get('z0loc'))
    t=time.time(); ce=J.cells(T); print('cells',time.time()-t,(np.diff(ce[0])>0).sum(),len(ce[1]))
    P=T['scan'][0][0]; ok=T['ok']; print(ok.sum(),T['d'][ok][[0,-1]]); m=16
    for i in np.where(ok)[0][::12]: print(round(T['d'][i],1), P[i,m,0].round(1), P[i,0,0].round(1), P[i,-1,0].round(1), 'v',T['scan'][0][1][i,m].round(2),'J',P[i,m,1:].round(0).tolist(),'S73',T['scan'][1][0][i,m,0].round(1), 'z19 max',T['z19'][min(i//6,len(T['z19'])-1)].max().round(2))
