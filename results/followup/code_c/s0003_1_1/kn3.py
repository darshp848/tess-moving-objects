"""kn3.py CLOUD POS : all listed orbits (a over 20 au) whose plane lies within 1.5 deg of the cloud; anomaly free; distance to the DECam places."""
import sys; from pk import *; from kn2 import runlist
C=np.load(W+sys.argv[1]); ca=np.array([[state(p)['el'][k] for k in('i','node')] for p in C[:400]]); L=[]
for s in json.load(open('/home/user/work/kd/supp.json')): L.append((s['name'],s['mpc'],s['a'],s['e'],s['i'],s['node'],s['peri'],s['src'][:40]))
for l in gzip.open('/home/user/work/kd/mpc/MPCORB.DAT.gz','rt',encoding='latin1'):
    try: w,O,i,e,a=[float(l[x:y]) for x,y in ((37,46),(48,57),(59,68),(70,79),(92,103))]
    except ValueError: continue
    if a>20: L.append((l[166:194].strip(),l[:7],a,e,i,O,w,'MPCORB '+l[117:136]+' M %s ep %s'%(l[26:35].strip(),l[20:25])))
S=[x for x in L if None not in x[2:7] and np.hypot(((ca[:,1]-x[5]+180)%360-180)*np.sin(np.radians(x[4])),ca[:,0]-x[4]).min()<1.5]; G=json.load(open(W+sys.argv[2])); print(len(S),'of',len(L),'orbits tested'); runlist(S,[G[0][0],G[-1][0]],[G[0][1:3],G[-1][1:3]],1300)
