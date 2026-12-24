import sys;sys.path.insert(0,'code')
from pqpage import *;from concurrent.futures import ThreadPoolExecutor
P=[l.split('\t')[0][2:] for l in open('sizes.txt') if '.parquet' in l]
def f(i):
    o=f'idx/{i:05d}.npy'
    if os.path.exists(o):return
    try:np.save(o,index(P[i]))
    except Exception as e:print('ERR',i,P[i],repr(e)[:200],flush=True)
t=time.time()
with ThreadPoolExecutor(6) as ex:
    for n,_ in enumerate(ex.map(f,range(len(P)))):
        if n%200==0:print(n,time.time()-t,flush=True)
print('done')
