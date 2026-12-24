import sys; sys.path.insert(0,'/home/user/tess-moving-objects')
import search
from search import clean, stack
if __name__=='__main__':
    clean.CFG['slow'].update(premask=0,grow=1.); clean.run(sys.argv[1],"slow",procs=3); stack.run(sys.argv[1],'slow')
