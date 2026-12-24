import sys; sys.path.insert(0,'/home/user/tess-moving-objects')
import search, os
from search import clean, stack
if __name__=='__main__':
    n=int(sys.argv[2]) if len(sys.argv)>2 else 3; d=sys.argv[1]; clean.CFG['fast'].update(premask=0,grow=1.)
    if not os.path.exists(d+'/fast_clean_done'): clean.run(d,'fast',procs=n); open(d+'/fast_clean_done','w').close()
    stack.run(d,'fast',procs=n); print('FAST DONE',d)
