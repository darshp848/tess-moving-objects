import sys,time,cProfile,pstats; sys.path.insert(0,'.')
from search import stack
from search.clib import L
L.omp_set_num_threads(1)
stack.W['F']=stack.Field('data/s0019_1_1','fast'); stack.job((1024,1024,(1,),1))
cProfile.run("r=stack.job((1024,1280,(1,),60))",'/tmp/o'); pstats.Stats('/tmp/o').sort_stats('tottime').print_stats(10)
