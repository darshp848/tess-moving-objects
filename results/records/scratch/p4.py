import sys,pickle,json,os,shutil,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'; d='/home/user/tess-moving-objects/data/s0019_1_4/'; o=S+'s0019_1_4/'
if not os.path.exists(o+'t_slow.json'):
    os.makedirs(o,exist_ok=True)
    for n in 'ND':
        A=np.load(d+f'{n}_slow.npy',mmap_mode='r'); B=np.lib.format.open_memmap(o+f'{n}_slow.npy',mode='w+',dtype='i1',shape=A.shape); B[:,1800:2000]=A[:,1800:2000]; B.flush()
    for f in ('meta.json','norm_slow.npy','peaks_slow_fwd.json','peaks_slow_rev.json','t_slow.json'): shutil.copy(d+f,o+f)
from search import orbit,geom,known; from search.stack import Field; from search.clib import L
L.omp_set_num_threads(1); F=Field(o,'slow'); J=json.load(open(o+'peaks_slow_fwd.json')); h=min((q for v in J.values() for q in v['hits']),key=lambda q:np.hypot(q['x']-71.94,q['y']-1900.31)); print(h)
print('tile',{k:v for k,v in J['0_1792'].items() if k!='hits'},'next in tile',[round(q['z'],1) for q in J['0_1792']['hits'][:4]])
for n in ('fwd','rev'): H=sorted([(round(q['z'],1),round(q['x']),round(q['y']),round(q['vx'],2),round(q['vy'],2)) for v in json.load(open(o+f'peaks_slow_{n}.json')).values() for q in v['hits']],reverse=True); print(n,H[:10])
print('hit path z',orbit.zscore(F,orbit.hit_path(F,h)[None],orbit.tile_norm(F,h)))
P=orbit.posterior(F,h,steps=4000,n=1000); print(json.dumps(P['summary'])); pickle.dump((h,P),open(S+'p4.pkl','wb')); e=P['el']; print({k:np.percentile(v,[2.5,16,50,84,97.5]).round(2).tolist() for k,v in e.items()},'retrograde',(e['i']>90).mean(),'e<.6',(e['e']<.6).mean())
orbit.predict(P,V=22.)
