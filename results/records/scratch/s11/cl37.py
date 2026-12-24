from env import *
import time
D=SC/'s0037_1_2'; meta=json.load(open(D/'meta.json')); bins=clean.groups(meta,1); T=len(bins); t0=time.time()
if not (D/'t_fast.json').exists():
    for n in ('N_fast.npy','D_fast.npy'): np.lib.format.open_memmap(D/n,mode='w+',dtype='i1',shape=(T,2048,2048))
    np.lib.format.open_memmap(D/'norm_fast.npy',mode='w+',dtype='f4',shape=(16,16)); prf.raw(37,1,2)
    for y in (1152,1280,1408,1536,1664): clean.work((str(D),y,'fast','',bins,'cube.npy')); print(y,round(time.time()-t0),flush=True)
    b=meta['bins']; json.dump([float(np.mean([b[i]['btjd'] for i in g])) for g in bins],open(D/'t_fast.json','w'))
F=stack.Field(D,'fast'); out={1:{},-1:{}}
for y0 in (1280,1536):
    for x0 in (256,512,768,1024):
        T_=F.tile(x0,y0); par,ng=geom.tracks(T_,F.cfg)
        for s in (1,-1):
            r=stack.one_tile(F,x0,y0,s,par,T_,ng,60); out[s][f'{x0}_{y0}']=r; print(x0,y0,s,round(time.time()-t0),'sd',r['sd'][0],[(round(h['x'],1),round(h['y'],1),round(h['vx'],2),round(h['vy'],2),'delta',round(h['delta'],1),'z',round(h['z'],1),'shape segs',h['seg']) for h in r['hits'][:4]],flush=True)
for s,n in ((1,'fwd'),(-1,'rev')): json.dump(out[s],open(D/f'peaks_fast_{n}.json','w'),default=float)
