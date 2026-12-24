"""Which allowed orbits pass T2 (f image), and where they are in Sector 38 camera 1 CCD 2."""
from common import *
import json
h_,S=pickle.load(open(D+'orbit.pkl','rb')); C=f.Cloud(S,120000,-110,770,h=4.); CC=json.load(open(D+'centres.json'))['c4d_190216_083251']; t=CC[2]+45/86400; E,N=f.offsets(C.at(t,'decam'),230.359905,-40.419516); d=np.hypot(E,N); i=np.where(d<5)[0]; print('orbits within 5" of T2',len(i),'of',len(d),'nearest',d.min().round(1)); q=C.q; el=q['el']
for k in ('a','e','i','q','r'): print(k,np.percentile(el[k][i],[2.5,50,97.5]).round(2))
w=known.wcs_of(known.field(38,1,2)); ob=known.tess(38); X=[]
for T in (2346.2366,2347.2366,2348.2366): U=C.O.seen(T+2457000,ob(T))[0]; X.append(np.array(known.sky2pix(w,*known.unit2sky(U[:,i]))))
print('S38 x',np.percentile(X[1][0],[2.5,50,97.5]).round(1),'y',np.percentile(X[1][1],[2.5,50,97.5]).round(1),'vx',np.percentile((X[2]-X[0])[0]/2,[2.5,50,97.5]).round(2),'vy',np.percentile((X[2]-X[0])[1]/2,[2.5,50,97.5]).round(2))
j=json.load(open('/home/user/run/results/part-d/s0038_1_2_slow.json')); print(list(j)); 
for k in ('peaks','fwd','hits'):
    if k in j: print(k,str(j[k])[:1500])
