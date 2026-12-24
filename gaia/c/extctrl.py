import sys;sys.path.insert(0,'now/gaia')
import os;os.environ['GAIA_WORK']='/home/user/w/ga/work'
import numpy as np,judge as J
A=0
for P in sys.argv[1:]:
    R=np.load(f'ext{P}.npz',allow_pickle=True)['obj'];S=[]
    for r in R:
        q=J.rules(r);n=len(r['tid']);S.append((' '.join(k for k,v in q.items() if not v),int(r['vis'][-1]+1),n,round(r['chi']/(2*n-6),2),round(r['score'],1),round(float(r['loo'][:,1].max()),1)))
    ok=[s for s in S if s[0] in('','r')];A+=len(ok);print('phase',P,'followed objects',len(S),'accepted',sum(s[0]=='' for s in S),'accepted but for distance',len(ok));print('   5+ visits & 8+ rows:',sorted([s[1:]+(s[0],) for s in S if s[1]>=5 and s[2]>=8],key=lambda s:s[2])[:8])
print('total',A)
