import sys; from orb import *; from search import load,clean,prf; from search.clib import corr,direct; from pathlib import Path; from concurrent.futures import ThreadPoolExecutor; from datetime import datetime; import re,time,os
s,c,k=map(int,sys.argv[1:4]); post=sys.argv[4]; d=Path(W+f'ts{s}_{c}_{k}'); d.mkdir(exist_ok=True)
def tpath(p,w,tb,sec):
    """pixel paths (n,T,2) of orbits p at cube times tb (barycentric BTJD)"""
    o=known.tess(sec); ts=tb-0.; c0=known.sky2unit(*[np.array([v]) for v in w.all_pix2world([[1024,1024]],0)[0]])[:,0]
    for _ in range(3): ts=tb-(o(ts)@c0)/C
    P=orbits(p,J0-5,ts.max()+2457003.); out=np.empty((len(p),len(ts),2)); g=np.linspace(ts[0],ts[-1],25); q=np.empty((len(p),25,2))
    for i,t in enumerate(g):
        ra,de=known.unit2sky(P.seen(t+2457000.,o(t))[0]); u=known.sky2unit(ra,de); near=c0@u>np.cos(np.radians(11)); x=np.full((len(p),2),np.nan)
        if near.any(): x[near]=w.all_world2pix(np.c_[ra[near],de[near]],0,quiet=True)
        q[:,i]=x
    from scipy.interpolate import CubicSpline
    ok=np.isfinite(q).all((1,2)); out[:]=np.nan; out[ok]=CubicSpline(g,q[ok],axis=1)(ts); return out
if __name__=='__main__':
    t0=time.time(); keys=load.frames(s,c,k); n=len(keys); f=np.load(post) if post.endswith('npy') else None
    mid=next(x for x in (load.grab(keys[j]) for j in range(n//3,n)) if x[1] is not None); ref=mid[1]; meta=dict(sector=s,cam=c,ccd=k,hours=1.,wcs=mid[2].tostring(sep='\n')); w=load.get_wcs(meta)
    T=np.array([datetime.strptime(re.search(r'tess(\d{13})-',q)[1],'%Y%j%H%M%S').timestamp()/86400 for q in keys]); grp=np.floor((T-T[0])*24+.25).astype(int); bins=[np.where(grp==g)[0] for g in np.unique(grp)]
    tb0=mid[0]['btjd']+(T-T[keys.index(mid[0]['key'])]); P=tpath(f[:1500],w,np.linspace(tb0[0],tb0[-1],30),s) if f is not None else np.array([w.all_world2pix(np.c_[q['track']['ra'],q['track']['dec']],0)[0]*(1-u)+w.all_world2pix(np.c_[q['track']['ra'],q['track']['dec']],0)[-1]*u for q in json.load(open(post))['fwd'] if q['id'] in ('fwd x1545 y1356','fwd x171 y420','fwd x1475 y532','fwd x1410 y378','fwd x1068 y127') for u in np.linspace(0,1,60)])[None]; X=P[np.isfinite(P).all((1,2))].reshape(-1,2); X=X[(X>-20).all(1)&(X<2068).all(1)]; m=np.zeros((16,16),bool)
    pad=int(sys.argv[5]) if len(sys.argv)>5 else 110
    for a in (-pad,0,pad):
        for b in (-pad,0,pad): i=((X+[a,b])//128).astype(int); i=i[((i>=0)&(i<16)).all(1)]; m[i[:,1],i[:,0]]=True
    print('frames',n,'bins',len(bins),'share of orbits with a path',np.isfinite(P).all((1,2)).mean().round(3),'blocks',m.sum(),flush=True); np.save(d/'blocks.npy',m)
    C_=np.lib.format.open_memmap(d/'cube.npy',mode='w+' if not (d/'cube.npy').exists() else 'r+',dtype='f2',shape=(len(bins),2048,2048)); B=[tuple(z) for z in np.argwhere(m)]
    log=d/'bins.jsonl'; done={json.loads(l)['bin']:json.loads(l) for l in open(log)} if log.exists() else {}
    def one(b):
        if b in done: return done[b]
        acc=0;ts=[];nz=[]
        for q in bins[b]:
            info,A,_=load.grab(keys[q])
            if A is None: continue
            D=A-ref; D-=load.expand(load.smooth_bg(D)); acc=acc+D; ts.append(info['btjd']); nz.append(float(1.4826*np.median(abs(D[::8,::8]))))
        if not ts: return dict(bin=b,n=0)
        acc=np.clip(acc/len(ts),-6e4,6e4)
        for y,x in B: C_[b,y*128:y*128+128,x*128:x*128+128]=acc[y*128:y*128+128,x*128:x*128+128]
        return dict(bin=b,btjd=float(np.mean(ts)),n=len(ts),noise=float(np.median(nz)))
    with ThreadPoolExecutor(3) as ex, open(log,'a') as L:
        for i,o in enumerate(ex.map(one,range(len(bins)))):
            if o['bin'] not in done: L.write(json.dumps(o)+'\n'); L.flush()
            if i%20==0: print(f'{time.time()-t0:.0f}s bin {i}/{len(bins)}',flush=True)
            out=done.setdefault(o['bin'],o)
    C_.flush(); meta['bins']=[done[b] for b in sorted(done) if done[b]['n']]; json.dump(meta,open(d/'meta.json','w')); print('loaded',flush=True)
