from sclean import *
K=json.load(open(f'kn/s{s:04}_c{c}_ccd{k}.json')); n=0
for tag in ('','i'):
    if not (d/f'N{tag}.npy').exists(): continue
    N=np.load(d/f'N{tag}.npy',mmap_mode='r+'); D=np.load(d/f'D{tag}.npy',mmap_mode='r+')
    for o in K:
        if not o['V']<19 or len(o.get('track',[]))<2: continue
        tr=np.array(o['track'],float); V=o['V']; rad=2+(12 if V<10 else 8 if V<13 else 5 if V<15 else 3.6 if V<17 else 2.6); x=np.interp(t,tr[:,0],tr[:,1],np.nan,np.nan); y=np.interp(t,tr[:,0],tr[:,2],np.nan,np.nan); n+=1
        for b in np.where(np.isfinite(x))[0]:
            a,e=max(int(x[b]-rad),0),min(int(x[b]+rad)+2,2048); f,h=max(int(y[b]-rad),0),min(int(y[b]+rad)+2,2048)
            if a>=e or f>=h: continue
            yy,xx=np.ogrid[f:h,a:e]; z=(xx-x[b])**2+(yy-y[b])**2<=rad*rad; N[b,f:h,a:e][z]=0; D[b,f:h,a:e][z]=0
    N.flush();D.flush()
print('masked',n)
