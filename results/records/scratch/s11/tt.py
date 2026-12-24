from env import *
# does the TESS track itself continue / where is each half on its own? fit each spacecraft orbit alone, and flux by segment
F=stack.Field(D,'fast'); h,S=pickle.load(open(SC/'orbit.pkl','rb')); M=orbit.Model(F,h['x'],h['y']); q=S['chain'][S['chain_z'].argmax()][None]; P=M.path(q)
from search.clib import direct
g=np.clip(((F.t-F.t[0])/2).astype(int),0,14); a,w=direct(F.N,F.D,P[...,0],P[...,1],g.astype('i4'),15,clean.UN,clean.UD); n=np.load(D/'norm_fast.npy')[14,3:8]; print('norm',n)
g0=np.median(n)
for i in range(15):
    if w[0,i]>5: print(round(F.t[0]+2*i+1,1),'S/N',round(a[0,i]/np.sqrt(w[0,i])/.9165,1),'flux e/s',round(a[0,i]/w[0,i]/np.sqrt(g0),2),'+-',round(1/np.sqrt(w[0,i]*g0),2))
