import sys,pickle,json,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import orbit,known,clean; from search.stack import Field; from search.clib import L,direct
L.omp_set_num_threads(1); S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
F=Field(S+'s0023_1_2','slow'); h,P=pickle.load(open(S+'p3.pkl','rb')); M=orbit.Model(F,h['x'],h['y']); Q=M.path(P['best']['p'])[0]; nm=orbit.tile_norm(F,h); z=lambda q:orbit.zscore(F,q,nm)
print('path',Q[[0,len(Q)//2,-1]].round(1).tolist(),'z',z(Q[None]),{k:v[0].round(2) for k,v in P['best']['el'].items()})
g=np.minimum((np.arange(len(F.t))*13//len(F.t)),12).astype('i4'); a,c=direct(F.N,F.D,Q[None,:,0],Q[None,:,1],g,13,clean.UN,clean.UD); print('13 slices',(a[0]/np.sqrt(np.maximum(c[0],.3))/nm[1]).round(1),'weights',c[0].round(1))
s=np.array([0,0.]); 
for i in (0,1): print('  odd/even bins' ,i,end=' '); m=(np.arange(len(F.t))%2==i).astype('i4'); aa,cc=direct(F.N,F.D,Q[None,:,0],Q[None,:,1],m,2,clean.UN,clean.UD); print((aa[0,1]/np.sqrt(cc[0,1])/nm[1]).round(1))
r=np.random.default_rng(1); o=np.c_[r.uniform(-500,1000,6000),r.uniform(-85,85,6000)]; o=o[np.hypot(*o.T)>10]; zc=z(Q+o[:,None]); mk=(np.abs(Q[len(Q)//2,0]+o[:,0]-1009)<60)&(np.abs(Q[len(Q)//2,1]+o[:,1]-229)<30); print('control',len(o),'sd',zc[~mk].std().round(2),'max away from Makemake',zc[~mk].max().round(2)); print('reversed',z((2*Q[len(Q)//2]-Q)[None]))
G=np.stack([v.ravel() for v in np.meshgrid(np.arange(-6,6.1,.5),np.arange(-6,6.1,.5))],1); best=lambda q:z(q+G[:,None]).max().round(2)
cb=[best(Q+q) for q in o[~mk][:250]]; print('control boxes 50/95/99%',np.percentile(cb,[50,95,99]).round(2))
for lab,f in (('col+512',lambda x:x+512),('col+1024',lambda x:x+1024),('col-512',lambda x:x-512),('2047-x',lambda x:2047-x),('mirror at 512: 1023-x',lambda x:1023-x),('1535-x+... mirror at 1024: 2047-x',lambda x:2047-x)):
    q=Q.copy(); q[:,0]=f(q[:,0]); print('  ghost',lab,best(q))
K=known.load_known(23,1,2); t=F.t; print('known bodies passing within 4 px of the track (V<20.5):')
for o_ in K:
    if len(o_.get('track',[]))<3 or o_['V']>20.5: continue
    A=np.array(o_['track']); D=np.hypot(np.interp(t,A[:,0],A[:,1],np.nan,np.nan)-Q[:,0],np.interp(t,A[:,0],A[:,2],np.nan,np.nan)-Q[:,1]); 
    if (D<4).any(): print('  ',o_['name'],o_['V'],'bins',int((D<4).sum()),'min',np.nanmin(D).round(1))
print('match',[(m['name'],m['V'],m['sep_px'],m['dv']) for m in known.match(23,1,2,F.tref,h['x'],h['y'],h['vx'],h['vy'],tol_px=40,tol_v=2)])
gn=np.load(F.d/'norm_slow.npy')[int(253//128),int(729//128)]; fl=a.sum()/c.sum()/np.sqrt(gn); print('flux',fl.round(3),'V',(21.09-2.5*np.log10(fl)).round(2))
# distance profile, prograde and retrograde
rr=np.random.default_rng(0); print('best S/N by distance: prograde | retrograde')
for d in (15,20,25,30,35,40,45,50,55,60,80):
    ve=np.sqrt(2*orbit.GM/(d+.7)); gv=np.linspace(-.8,.8,33)*ve/d; p,_=M.match(Q,np.full(33,np.log(d)),gv); out=[]
    for ret in (0,1):
        def ok(p): X,V=M.state(p); e=orbit.elements(X,V); return ((V*V).sum(1)<2*orbit.GM/np.linalg.norm(X,axis=1))&((e['i']>90)==bool(ret))
        def f(p): return np.where(ok(p),orbit.zscore(F,M.path(p),nm),-9)
        q=np.repeat(p,40,0)+rr.normal(size=(33*40,6))*np.array([3e-5,3e-5,1e-5,1e-5,0,0]); zz=f(q); k=np.argsort(-zz)[:4]; q,zz=q[k],zz[k]; s=1.
        for it in range(80):
            N=np.repeat(q,16,0)+rr.normal(size=(64,6))*np.array([2e-5,2e-5,1.5e-6,1.5e-6,0,2e-6])*s; y=f(N).reshape(4,16); j=y.argmax(1); b=y[np.arange(4),j]; u=b>zz; q[u]=N.reshape(4,16,6)[np.arange(4),j][u]; zz[u]=b[u]; s=max(.05,s*(1.1 if u.any() else .9))
        b=zz.argmax(); X,V=M.state(q[b:b+1]); e=orbit.elements(X,V); out.append((zz[b].round(2),{k:float(e[k][0].round(2)) for k in ('a','e','i')}) if zz[b]>-9 else 'none bound')
    print('  ',d,out,flush=True)
