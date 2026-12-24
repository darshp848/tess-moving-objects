"""Control skies of the survey share: links by visits, and the best scores with 5 or more visits. usage: ctl_share.py trackroot phases..."""
import sys,glob,numpy as np
for p in sys.argv[2:]:
    n=v=None;T=[]
    F=sorted(glob.glob(f'{sys.argv[1]}/ph{p}/*.npz')+glob.glob(f'{sys.argv[1]}/ph{p}/tracks/*.npz'))
    for f in F:
        z=np.load(f)
        for i in range(len(z['n'])): t=z['tid'][i];T.append((int(z['v'][i]),int(z['n'][i]),float(z['chi'][i]/(2*z['n'][i]-6)),float(z['s'][i]),t[t>0]))
    T.sort(key=lambda a:-a[3]);u=set();R=[]
    for a in T:
        q=set(a[4].tolist())
        if len(q&u)>=.5*len(q): continue
        u|=q;R.append(a)
    b=[a for a in R if a[0]>=5];c=[a for a in b if a[1]>=8 and a[2]<1.8];print(f"phase {p}: windows {len(F)}, links {len(T)}, merged {len(R)}, by visits {np.bincount([a[0] for a in R]).tolist()}, 5+ visits best scores {[round(a[3],1) for a in b[:4]]}, passing 5 visits, 8 detections, chi2: {[(a[0],a[1],round(a[2],2),round(a[3],1)) for a in c]}")
