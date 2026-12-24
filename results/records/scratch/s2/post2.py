from post1 import *
f=np.load('post0.npy'); c=f.mean(0); w_=c+(f-c)*2.; T=tprior(8.); l=T(w_); ok=np.isfinite(l); print('bound share',ok.mean()); np.save('post0w.npy',w_[ok])
s=comb([(-16.5,16.5,145)],'post2',start='post0w.npy',ts=8.,steps=1800,burn=600); rep(s)
