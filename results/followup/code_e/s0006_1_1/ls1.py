from e7 import *; import years as Y
h,S=pickle.load(open(W+'run/m1/orbit.pkl','rb')); C=f.Cloud(S,1500,-90,90,h=4.); mj0=C.T0-2400000.5
print({d:[round(x,1) for x in C.middle(mj0+d)[2:]] for d in (-60,-50,-45,-40,-33,33,40,45,50,60)})
have=dict(days=[],images={}); bad=Y.lister(C,-60,60,have); json.dump(have,open(W+'run/m1/list60.json','w')); print('bad',bad); L=Y.thin(sorted((r for r in have['images'].values() if r['maglim']>20),key=lambda r:r['mjd'])); print(len(have['images']),len(L)); print([(round(r['day'],1),r['filt'],round(r['maglim'],1)) for r in L])
