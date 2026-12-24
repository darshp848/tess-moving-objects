"""Region, position spread and motion of the TESS cloud at the exposures of the lists, with file-name times + 0 s."""
import sys,json,pickle,csv,io,numpy as np
sys.path[:0]=['/home/user/tess-moving-objects','/home/user/tess-moving-objects/tools/b']
from search import followup as f; from astropy.time import Time
D='/home/user/data/fu/s0011_1_2_fast_224_1538/'; h,S=pickle.load(open(D+'orbit.pkl','rb')); C=f.Cloud(S,20000,-420,420,h=2.); m0=C.T0-2400000.5
for ref in sys.argv[1:]:
    t=Time(f'20{ref[4:6]}-{ref[6:8]}-{ref[8:10]}T{ref[11:13]}:{ref[13:15]}:{ref[15:17]}').mjd
    ra,de,L,W=C.middle(t,'decam'); E,N=f.offsets(C.at(t,'decam'),ra,de); a,b=f.offsets(C.at(t+1/24,'decam'),ra,de)
    print(ref,round(t-m0,3),'RA %.5f Dec %.5f'%(ra,de),"region %.2f' x %.2f'"%(L,W),'E',np.percentile(E,[.5,2.5,97.5,99.5]).round(1),'N',np.percentile(N,[.5,2.5,97.5,99.5]).round(1),'corr',np.corrcoef(E,N)[0,1].round(2),'motion "/h E',np.percentile(a-E,[2.5,50,97.5]).round(2),'N',np.percentile(b-N,[2.5,50,97.5]).round(2))
