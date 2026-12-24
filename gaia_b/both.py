"""Run both seed types and merge. usage: both.py clean.npz tracklets.npz planets.npz out.pkl [rev]"""
import sys,time,pickle,numpy as np
from link import link
from link1 import link1
def merge(F):
    F=sorted(F,key=lambda f:(-f[1],-f[0],f[2]));used=set();out=[]
    for f in F:
        s=set(f[7].tolist())
        if len(s&used)>0.34*len(s): continue
        used|=s;out.append(f)
    return out
def bound(f): return 1/f[4]>-0.02     # unbound orbits out, near-parabolic comets stay
def ok(f): return f[1]>=4 and f[0]>=7 and f[2]<2 and bound(f)
def weak(f): return f[1]==3 and f[0]>=8 and f[2]<1 and bound(f)
def both(d,i,j,pl,rev=False,verbose=False,**k):
    a=link(d,i,j,pl,rev,verbose=verbose);b=link1(d,i,j,pl,rev,verbose=verbose);return merge(a+b),a,b
if __name__=='__main__':
    t=time.time();d=dict(np.load(sys.argv[1]));q=np.load(sys.argv[2]);pl=np.load(sys.argv[3]);rev=len(sys.argv)>5 and sys.argv[5]=='1'
    if len(sys.argv)>6: a=link(d,q['i'],q['j'],pl,rev);b=[];F=merge(a)      # pair+pair seeds only
    else: F,a,b=both(d,q['i'],q['j'],pl,rev,True)
    pickle.dump(F,open(sys.argv[4],'wb'))
    for n,x in (('pair+pair',a),('pair+single',b),('merged',F)): print(n,'links by visits',np.bincount([f[1] for f in x],minlength=5).tolist(),'accepted',sum(map(ok,x)),'weak',sum(map(weak,x)))
    print(round(time.time()-t),'s')
