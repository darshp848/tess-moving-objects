import ext,rule2,zstack; from r8 import go; from rule2 import *
import sys as _s
def use(lst,dirn,x):
    L=[r for r in json.load(open(lst)) if r['archive']=='ztf']; rule2.IM[:]=L; rule2.x=x; 
    if not os.path.islink('zdir') : pass
    if ext.raw.__name__!='rawd':
        src=open('ext.py').read().split("if __name__")[0]
    return L
