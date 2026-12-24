import sys,time,cProfile,pstats; sys.path.insert(0,'.')
from search import stack
from search.clib import L
L.omp_set_num_threads(1)
stack.W['F']=stack.Field('data/s0019_1_1','fast'); stack.job((1024,1024,(1,),1))
for y in (1280,1536,1792):
  t=time.time(); u=time.process_time(); r=stack.job((1024 if y<1700 else 1792,y if y<1700 else 1280,(1,-1),250)); h=r[1][1]; print(h["sd"],h["npeak"],r[1][-1]["npeak"],h["ntrack"],[(round(q["z0"],1),round(q["z"],1),round(q["delta"],1)) for q in h["hits"][:4]],time.time()-t,time.process_time()-u)
