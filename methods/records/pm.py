import sys; sys.path.insert(0,'/home/user/tess-moving-objects')
import search
from search import stack, clean
if __name__=='__main__':
    d='/home/user/tess-moving-objects/data/s0019_1_2'; clean.run(d,'fast','cube_m.npy',4,'_m'); stack.run(d,'fast',tag='_m',out='/home/user/runs/pm')
