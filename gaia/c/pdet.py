import numpy as np
O='/home/user/tess-moving-objects/gaia/c/'
par={'pooled':(20.76,.24),'early_f1':(20.77,.21),'early_f2':(20.93,.22),'late_f1':(20.59,.235),'late_f2':(20.77,.235)}
g=np.arange(12,21.31,.05)
def P(g,c,w):
    p=.96*.99/(1+np.exp((g-c)/w));return p*np.where(g>20.9,.5,1)*(g<=21.2)
np.savetxt(O+'pdet.csv',np.c_[[g]+[P(g,*v) for v in par.values()]].T,fmt='%.4f',delimiter=',',header='Session C, anchored fit, 10:00 UTC. chance of a log row per crossing of CCD rows 1-7 (edges and gaps included, reduce.py losses NOT included). g = calm G on board of the object; per-transit scatter is already included. early/late = OBMT rev before/after 4500; f1/f2 = field of view 1/2\ng,'+','.join(par))
