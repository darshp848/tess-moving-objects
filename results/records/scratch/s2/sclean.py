from strip import *; import shutil
meta=json.load(open(d/'meta.json')); m=np.load(d/'blocks.npy'); w=load.get_wcs(meta); UN,UD=clean.UN,clean.UD; cfg=clean.CFG['fast']
idx=np.array([b['bin'] for b in meta['bins']]); t=np.array([b['btjd'] for b in meta['bins']]); tn=np.array([b['noise'] for b in meta['bins']]); T=len(t)
def cl(src,tag,keep=False,only=None):
    """by 128 px blocks with a 4 px rim, nothing but N and D on disk"""
    cube=src if isinstance(src,np.ndarray) else np.load(d/src,mmap_mode='r'); mk=lambda n:np.lib.format.open_memmap(d/n,mode='w+',dtype='i1',shape=(T,2048,2048)); N=mk(f'N{tag}.npy'); D=mk(f'D{tag}.npy'); t0=time.time()
    for j,(y,x) in enumerate(np.argwhere(m if only is None else only)):
        ya,yb,xa,xb=max(0,y*128-4),min(2048,y*128+132),max(0,x*128-4),min(2048,x*128+132); X=np.array(cube[:,ya:yb,xa:xb]).astype('f4')[idx]; X=X+ADD(ya,yb,xa,xb) if tag else X; shp=X.shape[1:]; dead=(X==0).mean(0)>.5
        r,sg,sc=clean.block(X.reshape(T,-1),t,cfg,tn); sg=np.maximum(sg,.6*np.percentile(sg[~dead.ravel()],20)).reshape(shp); r=np.clip(r.reshape(X.shape)/(sg[None]*sc[:,None,None]),-cfg['clip'],cfg['clip']); G=T//6; q=r[:G*6].reshape(G,6,*shp).mean(1); rho=np.maximum(1,6*(q*q).mean(0)/np.maximum((r*r).mean(0),.05)/1.2)
        r/=np.sqrt(rho); sd=sg[None]*sc[:,None,None]*np.sqrt(rho); R=r/sd; IV=1/sd**2; R[:,dead]=0; IV[:,dead]=0; K=prf.kernel(prf.model(s,c,k,x*128+64,y*128+64),3).astype('f4')
        n=corr(R.astype('f4'),K); v=corr(IV.astype('f4'),K*K); u=(slice(None),slice(y*128-ya,y*128-ya+128),slice(x*128-xa,x*128-xa+128)); n,v=n[u],v[u]
        bad=(np.abs(n[:,::2,::2])>4*np.sqrt(np.maximum(v[:,::2,::2],1e-9))).mean((1,2)); bad=bad>max(.01,3*np.median(bad)+.005)
        if bad.mean()>.25: bad[:]=False
        n[bad]=0;v[bad]=0; g=max(float(np.median(v[~bad])),1e-6); s_=(slice(None),slice(y*128,y*128+128),slice(x*128,x*128+128))
        N[s_]=np.rint(np.clip(n/np.sqrt(g)*UN,-127,127)).astype('i1'); D[s_]=np.rint(np.clip(v/g*UD,0,127)).astype('i1')
        if j%10==0: print(tag,'block',j,f'{time.time()-t0:.0f}s',flush=True)
    N.flush();D.flush()
INJ=[]
def ADD(ya,yb,xa,xb):
    o=np.zeros((T,yb-ya,xb-xa),'f4')
    for b,cx,cy,z in INJ:
        y0,y1,x0,x1=max(cy-5,ya),min(cy+6,yb),max(cx-5,xa),min(cx+6,xb)
        if y0<y1 and x0<x1: o[b,y0-ya:y1-ya,x0-xa:x1-xa]+=z[y0-cy+5:y1-cy+5,x0-cx+5:x1-cx+5]
    return o
def zpath(N,D,Q):
    Q=np.where(np.isfinite(Q),Q,-99); a,b=direct(N,D,Q[...,0],Q[...,1],np.zeros(T,'i4'),1,UN,UD); return a[:,0]/np.sqrt(np.maximum(b[:,0],1e-3)),b[:,0]
def inject(V,n,seed=3):
    f=np.load(post); rng=np.random.default_rng(seed); P=tpath(f,w,t,s); mid=P[:,T//2]; ii=np.where(np.isfinite(P).all((1,2))&(mid>80).all(1)&(mid<1968).all(1))[0]; ch=[]
    for i in rng.permutation(ii):
        if all(np.hypot(*(mid[i]-mid[j]))>130 for j in ch): ch.append(i)
        if len(ch)==n: break
    only=np.zeros((16,16),bool); fl=10**(-.4*(V-.65-20.44)); L=[]
    for i in ch:
        v=P[i,-1]-P[i,0]; v/=np.hypot(*v); o=np.array([-v[1],v[0]])*rng.uniform(8,20)*rng.choice([-1,1]); Q=P[i]+o; A=prf.model(s,c,k,*mid[i]); dv=np.gradient(Q,t,axis=0)/24; L.append(dict(i=int(i),dx=o.tolist()))
        for b in range(T):
            cx,cy=np.rint(Q[b]).astype(int)
            if 5<=cx<2043 and 5<=cy<2043:
                INJ.append((b,cx,cy,sum(fl/3*prf.stamp(A,Q[b,0]+u*dv[b,0]-cx,Q[b,1]+u*dv[b,1]-cy)[0] for u in (-1/3,0,1/3)))); only[cy//128,cx//128]=True
    json.dump(L,open(d/'inj.json','w')); cl('cube.npy','i',only=only&m)
if __name__=='__main__': cl('cube.npy',''); inject(21.7,5); os.remove(d/'cube.npy'); print('clean done')
