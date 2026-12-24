import sys,pickle,numpy as np
sys.path[:0]=['/home/user/fu']; from search import followup as f,orbit
D='/home/user/data/fu/s0007_1_3_slow_1666_1976/'; h,S=pickle.load(open(D+'orbit.pkl','rb')); C=f.Cloud(S,30000,-5,15,seed=2,h=2.); k=np.random.default_rng(2).choice(len(S['chain']),30000,replace=False); z=S['chain_z'][k]; i=orbit.pack(S['frame'],S['chain'][k],z)['el']['i']
a=np.hypot(*f.offsets(C.at(58511.21041,'decam'),120.644677,2.817535)); b=np.hypot(*f.offsets(C.at(58510.18319,'decam'),120.66728-1.46/3600/.99879,2.81379-3.98/3600))
for n,m in (('all',a<99),('night 2 within 0.6"',a<.6),('both: 0.6" and 1"',(a<.6)&(b<1.)),('night 2, forward',(a<.6)&(i<90)),('night 2, backward',(a<.6)&(i>90)),('both, forward',(a<.6)&(b<1)&(i<90))): print(n,m.sum(),'TESS z 2.5/50/97.5/max',np.percentile(z[m],[2.5,50,97.5,100]).round(2),'share forward',(i[m]<90).mean().round(2))
