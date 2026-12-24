"""depth of the log itself with time: share of faint rows in one page of many files"""
import sys;sys.path.insert(0,'code')
from pqpage import *
P=[l.split('\t')[0][2:] for l in open('sizes.txt') if '.parquet' in l];st={}
for i,p in enumerate(P):
    r=int(re.search(r'rev(\d+)-',p)[1]);st.setdefault(r,i)
R=sorted(st);sel=[r for r in R if r<1700][::4]+[r for r in R if r>=1700][::60]
for r in sel:
    x=np.load(f'idx/{st[r]:05d}.npy');h=np.zeros((2,8))
    for j in np.linspace(3,x.shape[1]-3,5).astype(int):
        o,s,do=(int(v) for v in x[slot('g'),j:j+1].tolist()+x[slot('g')+1,j:j+1].tolist()+x[slot('g')+2,j:j+1].tolist())
        z=fetch(P[st[r]],x[:,j],('tid','g'));f=(z['tid']>>15)&3;G=21-z['g']/64
        for F in(0,1):h[F]+=np.histogram(G[f==F],[19,19.5,20,20.2,20.4,20.6,20.8,20.95,21.01])[0]
    h/=h[:,:2].sum(1)[:,None];print(r,'f1',h[0,2:].round(2),'f2',h[1,2:].round(2),flush=True)
