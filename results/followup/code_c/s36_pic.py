"""Picture for the S36 peak: test 3 values of shifted places, artificial sources and the peak."""
import json,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
J=json.load(open('/home/user/work/fu_s36/ctl3.json')); f,a=plt.subplots(figsize=(8,3.4)); L=[('60 shifted places','ctl','0.45'),('artificial r 22.6','22.6','tab:blue'),('artificial r 22.3','22.3','tab:blue'),('artificial r 22.0','22.0','tab:blue')]; rng=np.random.default_rng(0)
for i,(n,k,c) in enumerate(L): v=[x[0] for x in J[k]]; a.plot(v,i+rng.uniform(-.15,.15,len(v)),'o',color=c,ms=5,alpha=.7)
a.set_yticks(range(4),[l[0] for l in L]); a.axvline(6.75,color='tab:orange'); a.text(6.8,3.3,'the peak, 6.75',color='tab:orange',va='bottom'); a.set_ylim(-.5,3.8); a.set_xlabel('best value of one free orbit through 44 ZTF images within 47 days'); a.set_title('S36 1-4 (792, 792): ZTF test 3',fontsize=11)
for s in ('top','right'): a.spines[s].set_visible(False)
f.tight_layout(); f.savefig('/home/user/tess-moving-objects/results/followup/s0036_792_792_ground.png',dpi=90)
