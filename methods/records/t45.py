import sys; sys.path.insert(0,'/home/user/tess-moving-objects')
import search, numpy as np
from search import stack, clean
from pathlib import Path
if __name__=='__main__':
    d=Path('/home/user/tess-moving-objects/data/s0019_1_2')
    stack.run(d,'fast',signs=(1,),tag='_h',out='/home/user/runs/honest')
    clean.run(d,'fast','cube_m.npy',4,'_m'); stack.run(d,'fast',tag='_m',out='/home/user/runs/now')
    a=np.load(d/'N_fast_m.npy',mmap_mode='r+')
    for k in range(len(a)): a[k]=-a[k]
    a.flush(); stack.run(d,'fast',tag='_m',out='/home/user/runs/neg')
