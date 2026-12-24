import joint,orb,numpy as np
G=[(58410.18479,25.215138,-6.550192,.15,'decam')]
P,x=joint.cloud(G,n=1500,verbose=True); np.save(orb.W+'cloudA.npy',P); print(joint.show(P)); e=orb.els(P)
for nm,mj in (('180921 i',58382.35872),('180921 other i',58382.35735),('181130 r',58452.16795),('181130 g',58452.16932)):
    s=orb.sky(P,[orb.obs(mj,'decam')])[0]
    for l,w in (('all',e['e']<1),('e<.4',e['e']<.4)):
        a=s[:,w]; m=np.median(a,1); X=np.stack([(a[0]-m[0])*np.cos(np.radians(m[1])),a[1]-m[1]])*3600; print(nm,l,w.sum(),'%.5f %.5f'%tuple(m),'cov',np.cov(X).round(2).tolist(),'95%% ranges E %s N %s'%(np.percentile(X[0],[2.5,97.5]).round(1),np.percentile(X[1],[2.5,97.5]).round(1)))
