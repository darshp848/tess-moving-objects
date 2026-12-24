from env import *
import time
F=stack.Field(D,'fast'); h=HIT
json.dump({'768_1792':dict(mean=-.1038,sd=[.9165]*5,dmin=60.,hits=[h])},open(D/'peaks_fast_fwd.json','w'))
# first: which distance and radial speed fits, both directions
M=orbit.Model(F,h['x'],h['y']); norm=orbit.tile_norm(F,h); Q=orbit.hit_path(F,h); print('norm',norm,'drift px',M.drift[[0,-1]],'polyerr',M.fiterr)
S=orbit.posterior(F,h,n=2000,walkers=128,steps=2400); pickle.dump((h,S),open(SC/'orbit.pkl','wb')); print(json.dumps(S['summary'],indent=0))
q=orbit.pack(S['frame'],S['chain'][::20],S['chain_z'][::20]); e=q['el']; b=e['i']>90; print('backward share',b.mean())
pc=lambda v:np.round(np.percentile(v,[2.5,16,50,84,97.5]),3)
for n,k in (('forward',~b),('backward',b)):
    if k.sum()>5:
        print(n,k.sum(),'zmax',q['z'][k].max()); [print('  ',c,pc(e[c][k])) for c in ('r','a','e','i','q','node','peri')]; print('   delta',pc(q['delta'][k]))
