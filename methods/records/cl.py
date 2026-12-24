import sys; sys.path.insert(0,'/home/user/tess-moving-objects')
import search
from search import clean
if __name__=='__main__':
    for m in sys.argv[2:]: clean.CFG[m].update(premask=0,grow=1.); clean.run(sys.argv[1],m)
