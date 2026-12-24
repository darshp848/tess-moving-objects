import sys,cProfile,pstats,json,numpy as np; sys.path.insert(0,'.')
from search import clean as c
d='data/s0019_1_2'; m=json.load(open(d+'/meta.json')); b=c.groups(m,1)
for n in 'ND': np.lib.format.open_memmap(d+f'/{n}_fast.npy',mode='w+',dtype='i1',shape=(len(b),2048,2048))
np.lib.format.open_memmap(d+'/norm_fast.npy',mode='w+',dtype='f4',shape=(16,16))
cProfile.run("c.work((d,1024,'fast',None,b,'cube.npy'))",'/tmp/o'); pstats.Stats('/tmp/o').sort_stats('tottime').print_stats(12)
