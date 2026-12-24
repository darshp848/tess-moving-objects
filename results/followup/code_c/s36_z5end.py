"""Summary of rule 5. Orbit 16 is left out: its chain spread over degrees (sampler failure), so it gives no number."""
import numpy as np; W='/home/user/work/fu_s36/'
Z=[np.load(W+f'z5_{n}.npz') for n in range(20)]; k=[i for i,q in enumerate(Z) if np.isfinite(q['z'])]; z=np.array([Z[i]['z'] for i in k]); C=np.array([Z[i]['c'] for i in k]); c=C.max(0); I=np.array([Z[i]['inj'] for i in k]); l=np.percentile(c,99)
print('orbits used',len(k),'S/N',z.round(2)); print('highest %.2f (orbit %d); 200 shifted sets: median %.2f 99%% %.2f max %.2f; p %.3f'%(z.max(),k[z.argmax()],np.median(c),l,c.max(),(1+(c>=z.max()).sum())/201)); print('artificial r 22.0, 22.3 above the 99%% level: %.2f %.2f; share with S/N above the real highest: '%tuple((I>l).mean(0)),(I>z.max()).mean(0).round(2))
