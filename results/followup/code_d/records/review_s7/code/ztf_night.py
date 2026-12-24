"""Per-night ZTF test. A night with many images is one epoch: a fixed residue stays under the track all night.
For each night: S_n at the place and at 400 offsets; z_n = (S_n - median controls)/scatter of that night's controls. Combined Z = sum(z_n)/sqrt(N).
The same sum at each of the 400 offsets gives the control distribution."""
import sys,pickle,numpy as np
W='/home/user/data/fu/review_s7/ztf/'; C=[]
for t in sys.argv[1:]:
    c=pickle.load(open(W+f'keep_{t}.pkl','rb'))
    for x in c: x['tag']=t
    C+=c
seen=set(); C2=[]
for x in sorted(C,key=lambda x:x['mjd']):
    k=(round(x['mjd'],5),x['filt'])
    if k in seen or not np.isfinite(x['w']) or x['w']<=0: continue
    seen.add(k); C2.append(x)
w0=np.array([x['w'] for x in C2]); sd0=np.array([1.4826*np.nanmedian(abs(x['m']-np.nanmedian(x['m']))) for x in C2]); C=[x for x,a,b in zip(C2,w0,sd0) if a<2.5*np.median(w0) and 0.75<b<1.15]
mj=np.array([x['mjd'] for x in C]); w=np.array([x['w'] for x in C]); M=np.clip(np.array([x['m'] for x in C],float),-6,6); fl=np.array([x['filt'] for x in C]); night=np.floor(mj+0.3).astype(int); c0=M.shape[1]//2
rng=np.random.default_rng(11); off=[]
while len(off)<400:
    r,a=rng.uniform(10,45),rng.uniform(0,2*np.pi); off.append((int(round(r*np.cos(a)/.5)),int(round(r*np.sin(a)/.5))))
oi=np.array([c0+i for i,j in off]); oj=np.array([c0+j for i,j in off])
rows=[]
for n in sorted(set(night)):
    u=night==n; m=M[u]; ww=w[u][:,None,None]; ok=np.isfinite(m); Z=(np.where(ok,m,0)*ww).sum(0)/np.sqrt(np.maximum((ok*ww**2).sum(0),1e-12)); ct=Z[oj,oi]; med=np.median(ct); sc=max(1.4826*np.median(abs(ct-med)),0.5)
    rows.append((n,u.sum(),Z[c0,c0],sc,(Z[c0,c0]-med)/sc,(ct-med)/sc,np.sqrt((w[u]**2).sum()),(mj[u].max()-mj[u].min())*24))
def comb(sel,name):
    R=[r for r in rows if sel(r)]
    if len(R)<2: print(f'{name:34s}: too few nights'); return
    z=np.array([r[4] for r in R]); Zc=z.sum()/np.sqrt(len(R)); ctl=np.array([r[5] for r in R]).sum(0)/np.sqrt(len(R))
    print(f'{name:34s}: nights {len(R):3d} images {sum(r[1] for r in R):4d}  Z {Zc:+6.2f} | controls: scatter {1.4826*np.median(abs(ctl-np.median(ctl))):.2f} highest {ctl.max():.2f}, as high as Z: {(ctl>=Zc).sum()} of 400 | nights with z>0: {(z>0).sum()} of {len(z)}, median z {np.median(z):+.2f}')
print('blocks',sys.argv[1:],'images',len(C),'nights',len(rows))
comb(lambda r:True,'all nights'); comb(lambda r:r[1]<6,'nights with fewer than 6 images'); comb(lambda r:r[1]>=6,'nights with 6 or more images'); comb(lambda r:r[0]%2==0,'even nights'); comb(lambda r:r[0]%2==1,'odd nights')
print('nights with 6 or more images, one by one (hours = time from first to last image):')
for r in rows:
    if r[1]>=6: print(f'   MJD {r[0]} images {r[1]:3d} over {r[7]:.1f} h: S {r[2]:+6.2f}, scatter of that night\'s controls {r[3]:.2f}, z {r[4]:+5.2f}, controls as high: {(r[5]>=r[4]).sum()} of 400, S expected for r 22.5: {r[6]:.1f}')
