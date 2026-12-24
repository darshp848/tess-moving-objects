import sys,json,numpy as np; sys.path[:0]=['/home/user/tess-moving-objects/results/followup/code_e','/root/work/fu13']
import p4w,nbody; from search import orbit,known
f=p4w.orb('p4fin'); S=orbit.pack(f['fr'],f['p'][None],np.zeros(1)); J=[]
for s in (11,27,39):
    T=known.tess(s); m=known.mids()[s]-2457000; t=np.linspace(m-12,m+12,9); O=orbit.Orbits(S['bary'],S['jd'],min(S['jd'][0],m+2456985)-3,max(S['jd'][0],m+2457015)+3); r=np.array([np.array(known.unit2sky(O.seen(a+2457000,T(a))[0]))[:,0] for a in t]); n=known.sky2unit(*r[4]); J.append(dict(id=f'p4 S{s}',btjd=[float(a+T(a)@n/173.1446) for a in t],ra=r[:,0].tolist(),dec=r[:,1].tolist()))
json.dump(J,open('/root/work/fu13/td4.json','w'))
