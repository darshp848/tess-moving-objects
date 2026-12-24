import sys,glob,json,numpy as np
S='/tmp/claude-0/-home-user-tess-moving-objects/b98f4d73-f460-528c-9c0c-aa5fe8b46126/scratchpad/'
d=np.load(S+'out/mergA2.npz');T=d['tid'];ob=dict(zip(T.tolist(),d['obj'].tolist()));jd=dict(zip(T.tolist(),d['jd'].tolist()));M=json.load(open(S+'out/injA2.json'))
print('duplicate tids',len(T)-len(np.unique(T)),'injected dup',(np.unique(T[d['obj']>=0],return_counts=True)[1]>1).sum())
g=lambda t:np.array([ob.get(int(x),-1) for x in t])
cat=lambda L,k:np.concatenate([z[k] for z in L])
P=[np.load(f) for f in glob.glob(S+'cmpI/pairs/rev*.npz')];a,b=cat(P,'a'),cat(P,'b');oa=g(a);tp=(oa>=0)&(oa==g(b));npair=np.bincount(oa[tp],minlength=400)
Q=[np.load(f) for f in glob.glob(S+'cmpI/seeds/seeds_*.npz')];o=[g(cat(Q,k)) for k in('a1','b1','a2','b2')];ts=(o[0]>=0)&(o[0]==o[1])&(o[0]==o[2])&(o[0]==o[3]);ns=np.bincount(o[0][ts],minlength=400)
q=np.load(S+'out/tA.npz')
found={}
for f in glob.glob(S+'cmpI/tracks/tracks_*.npz'):
    z=np.load(f)
    for i in range(len(z['n'])):
        x=g(z['tid'][i][z['tid'][i]>0]);u,c=np.unique(x[x>=0],return_counts=True)
        if len(u): found[int(u[c.argmax()])]=max(found.get(int(u[c.argmax()]),0),int(z['v'][i]))
el=[k for k,m in enumerate(M) if m['visits']>=4 and m['kept']>=7]
def best(k,w=205):
    t=np.sort(d['jd'][d['obj']==k]);v=t[np.r_[True,np.diff(t)>3]];return max(((v>=x)&(v<x+w)).sum() for x in v)
print('eligible',len(el),'A has a true pair',sum(npair[k]>0 for k in el),'pairs>=2',sum(npair[k]>1 for k in el),'true seed',sum(ns[k]>0 for k in el),'track any',sum(k in found for k in el))
s=[k for k in el if ns[k]>0];n4=[k for k in s if best(k)>=4];print('seeded',len(s),'with >=4 visits inside 205 days',len(n4),'found',sum(k in found for k in n4)); n5=[k for k in s if best(k,365)>=4];print('>=4 in 365 d',len(n5),'found',sum(k in found for k in n5))
