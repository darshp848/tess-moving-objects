import json,collections; from orb import *; from fit2 import region
X=np.load(D+'out/cloud2.npz')['X'][:400]; L=json.load(open(D+'out/ssois_all.json')); g=collections.defaultdict(list)
for x in L: g[x['archive'],int(x['mjd'])].append(x)
for k in sorted(g,key=lambda k:k[1]):
    x=g[k][0]; q=region(X,x['mjd'],'decam'); print(k[0],k[1],len(g[k]),'sd %.0f x %.0f'%tuple(q[2]),round(q[0],3),round(q[1],3),' '.join(f"{y['image'][:17]}:{y['filt'][:2]}:{y['exptime']:.0f}" for y in g[k][:6]))
