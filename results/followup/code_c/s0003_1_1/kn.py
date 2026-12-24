"""kn.py CLOUD.npy : listed orbits whose plane and shape fit the cloud; then mean anomaly free against the DECam places."""
import sys; from pk import *
C=np.load(W+sys.argv[1]); E=[state(p)['el'] for p in C[:400]]; ca=np.array([[e[k] for k in('i','node','a','e','peri')] for e in E]); print('cloud node',np.percentile(ca[:,1],[1,50,99]).round(2),'i',np.percentile(ca[:,0],[1,50,99]).round(2),'peri',np.percentile(ca[:,4],[5,50,95]).round(1))
L=[]
for s in json.load(open('/home/user/work/kd/supp.json')): L.append((s['name'],s['mpc'],s['a'],s['e'],s['i'],s['node'],s['peri'],s['src'][:40]))
for l in gzip.open('/home/user/work/kd/mpc/MPCORB.DAT.gz','rt',encoding='latin1'):
    try: w,O,i,e,a=[float(l[x:y]) for x,y in ((37,46),(48,57),(59,68),(70,79),(92,103))]
    except ValueError: continue
    if a>20: L.append((l[166:194].strip(),l[:7],a,e,i,O,w,'MPCORB '+l[117:136]))
print(len(L),'orbits'); H=[]
for x in L:
    if None in x[2:7]: continue
    d=np.hypot(((ca[:,1]-x[5]+180)%360-180)*np.sin(np.radians(x[4])),ca[:,0]-x[4]).min()      # angle between planes
    j=(abs(ca[:,2]-x[2])<np.maximum(1,.06*x[2]))&(abs(ca[:,3]-x[3])<.05); H.append((round(float(d),3),bool(j.any()),*x))
H.sort(); print('closest planes:'); [print(h) for h in H[:14]]
