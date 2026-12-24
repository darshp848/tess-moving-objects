"""Reviewer's ZTF statistic. ztf_an.py tag [tag ...]"""
import sys,pickle,numpy as np
W='/home/user/data/fu/review_s7/ztf/'; C=[]
for t in sys.argv[1:]:
    c=pickle.load(open(W+f'keep_{t}.pkl','rb')); 
    for x in c: x['tag']=t
    C+=c
# drop duplicates (same mjd, filter) and unusable
seen=set(); C2=[]
for x in sorted(C,key=lambda x:x['mjd']):
    k=(round(x['mjd'],5),x['filt'])
    if k in seen or not np.isfinite(x['w']) or x['w']<=0: continue
    seen.add(k); C2.append(x)
n0=len(C2); w0=np.array([x['w'] for x in C2]); sd0=np.array([1.4826*np.nanmedian(abs(x['m']-np.nanmedian(x['m']))) for x in C2])
C=[x for x,a,b in zip(C2,w0,sd0) if a<2.5*np.median(w0) and 0.75<b<1.15]; print('dropped for a bad noise estimate (weight above 2.5 x median, or map scatter outside 0.75-1.15):',n0-len(C),'of',n0,'(change made after the first look at block B, where star residues gave controls of 50,000)')
mj=np.array([x['mjd'] for x in C]); w=np.array([x['w'] for x in C]); M=np.clip(np.array([x['m'] for x in C],float),-6,6); fl=np.array([x['filt'] for x in C]); tg=np.array([x['tag'] for x in C]); ex=np.array([x['expt'] for x in C])
g=np.arange(-50,50.01,.5); c0=len(g)//2; night=np.floor(mj+0.3).astype(int)   # Palomar night
cnt={n:(night==n).sum() for n in set(night)}; npn=np.array([cnt[n] for n in night])
rng=np.random.default_rng(11); off=[]
while len(off)<400:
    r,a=rng.uniform(10,45),rng.uniform(0,2*np.pi); off.append((int(round(r*np.cos(a)/.5)),int(round(r*np.sin(a)/.5))))
def stack(use):
    m=M[use]; ww=w[use][:,None,None]; ok=np.isfinite(m); S=np.where(ok,m,0)*ww; return S.sum(0)/np.sqrt(np.maximum((np.where(ok,1,0)*ww**2).sum(0),1e-12))
def test(name,use,show=False):
    if use.sum()<3: print(f'{name:38s} images {use.sum()}: too few'); return None
    Z=stack(use); s0=Z[c0,c0]; ct=np.array([Z[c0+j,c0+i] for i,j in off]); 
    # robust scatter of the stack map away from the centre: are the controls unit-normal?
    k=np.unravel_index(np.nanargmax(Z[c0-6:c0+7,c0-6:c0+7]),(13,13)); pk=Z[c0-6:c0+7,c0-6:c0+7][k]; dE,dN=(k[1]-6)*.5,(k[0]-6)*.5
    # flux: weighted mean of z_i / w_i in units of the r 22.5 flux
    zz=M[use][:,c0,c0]; ww=w[use]; f=np.nansum(zz*ww)/np.nansum(ww**2); mag=22.5-2.5*np.log10(f) if f>0 else np.nan
    exp225=np.sqrt((ww**2).sum())
    print(f'{name:38s} images {use.sum():3d} nights {len(set(night[use])):3d}  S at the place {s0:+6.2f} | controls: median {np.median(ct):+.2f} scatter {1.4826*np.median(abs(ct-np.median(ct))):.2f} highest {ct.max():.2f}, as high as S: {(ct>=s0).sum()} of 400 | peak within 3": {pk:.2f} at E {dE:+.1f} N {dN:+.1f} | mag {mag:.2f} | S expected for 22.5: {exp225:.1f}')
    if show:
        print('   map of S, 0.5" steps, +-3" (north up, east left):')
        for r in range(c0+6,c0-7,-1): print('   '+' '.join('%5.1f'%Z[r,c] for c in range(c0+6,c0-7,-1)))
    return Z
print('images',len(C),'filters',{f:int((fl==f).sum()) for f in set(fl)},'exposure times',{float(e):int((ex==e).sum()) for e in set(ex)},'nights',len(set(night)),'largest nights',sorted(cnt.values())[-6:])
al=np.ones(len(C),bool); Z=test('ALL',al,True)
for t in sorted(set(tg)): test('block '+t,tg==t)
test('r only',fl=='zr'); test('g only',fl=='zg'); test('i only',fl=='zi')
test('nights with fewer than 6 images',npn<6,True); test('nights with 6 or more images',npn>=6)
od=np.argsort(mj); h=np.zeros(len(C),bool); h[od[::2]]=True; test('every second image, a',h); test('every second image, b',~h)
nn=np.array(sorted(set(night))); hn=np.isin(night,nn[::2]); test('every second night, a',hn); test('every second night, b',~hn)
zz=M[:,c0,c0]; print('share of images with positive value at the place: %.2f'%np.mean(zz>0),' share of sum(w z) from the 10 largest terms: %.2f'%(np.sort(zz*w)[-10:].sum()/np.sum(zz*w)))
np.save(W+'stack_'+'_'.join(sys.argv[1:])+'.npy',Z)
