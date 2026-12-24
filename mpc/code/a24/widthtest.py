"""How often does a true star-like copy of this brightness fail the width rule (0.7 to 1.5)? 60 copies in empty places of the same image."""
from run import *
for t in sys.argv[1:]:
    o=json.load(open(W+f'res/{t}.json')); F=Frame(L[t]['id']); P=build(F)[0]; ob=sep.extract(F.a,1.6,err=1/np.sqrt(F.ivm),mask=F.bad,minarea=4); rng=np.random.default_rng(3); ks=np.exp(np.linspace(np.log(.4),np.log(2.5),25)); w=[]
    while len(w)<60:
        X,Y=o['x']+rng.uniform(-450,450),o['y']+rng.uniform(-450,450); c=F.cut(X,Y)
        if c is None or np.hypot(ob['x']-X,ob['y']-Y).min()<2*F.f or (c[1][rr<1.8*F.f]<=0).any(): continue
        d=c[0]+o['flux']*P.at(X-c[2],Y-c[3]); w.append(ks[np.argmin([pfit(F,P,X,Y,k=k,a=d,rad=1.8*F.f,at=(X,Y))[6] for k in ks])])
    w=np.array(w); print(t,o['filt'],'S/N %.1f, width of object %.2f; copies: median %.2f, 16-84%% %.2f to %.2f, fail the rule %d of 60, as narrow as the object %d of 60'%(o['sn'],o['width'],np.median(w),*np.percentile(w,[16,84]),((w<.7)|(w>1.5)).sum(),(w<=o['width']+.001).sum()),flush=True)
