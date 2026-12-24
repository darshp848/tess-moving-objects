import sys; sys.path[:0]=['/home/user/lk/tools/p','/home/user/lk','/home/user/lk/tools/c']
import numpy as np, third
from lite import link
B=[('s0020_1_2','slow',683,334),('s0047_1_2','slow',988.6,846),('s0060_1_1','slow',1181,1404)]; C=[('s0020_1_2','slow',435.5,352.7),('s0047_1_2','slow',1208.2,258.5)]
f=lambda q:{k:round(float(q[k]),3) for k in ('chi2','dof','prob','r','sigma_r','a','e','i','q','rho')}
tb=[third.track(*t) for t in B]; tc=[third.track(*t) for t in C]
print('B three',f(link.fit(tb)),'V',[round(t['V'],2) for t in tb],'own dist',[round(t['delta'],1) for t in tb]); print('B 20+47',f(link.fit(tb[:2]))); print('B 47+60',f(link.fit(tb[1:])))
print('C 20+47',f(link.fit(tc)),link.verdict(link.fit(tc)),'V',[round(t['V'],2) for t in tc],'own dist',[round(t['delta'],1) for t in tc])
