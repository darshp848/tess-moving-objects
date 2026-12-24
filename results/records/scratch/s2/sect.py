from orb import *
f=np.load('post1.npy')[:200]; M=known.mids(); O=orbits(f,J0-10,J0+2700)
for s,m in sorted(M.items()):
    m=m if m>1e5 else m+2457000
    if not J0+20<m<J0+2690: continue
    q=O.seen(m,earth(m))[0]; ra,de=known.unit2sky(q); 
    if s>=27 : print(s,Time(m,format='jd').iso[:10],np.percentile((ra+180)%360-180,[5,50,95]).round(1),np.percentile(de,[5,50,95]).round(1))
