"""s48_pred.py CHAIN LIST DAY0 DAY1 [DAY0 DAY1 ...] : images in these windows are predicted by the chain; best S/N over the chain against 200 rigid shifts."""
from s48_zfit import *
def predict(chain,rows,win,n=1500,rmin=40,rmax=120,seed=5,lab=''):
    rng=np.random.default_rng(seed); Q=chain[rng.choice(len(chain),n)]; o=[r for r in rows if r['info']<33554432 and r['maglim']>=19.0 and any(a<=r['day']<b for a,b in win)]
    E=zs.offs(Q,o); g=np.abs(E).max((1,2)); h=int(np.ceil(np.percentile(np.abs(E).reshape(len(o),-1),99.9,axis=1).max()))+rmax+5; print(lab,len(o),'images; sd at most %.1f arcsec, half size %d'%(E.std(2).max(),h),flush=True)
    S=Set(o,Q,half=h,nw=7); dep=25-2.5*np.log10(5/np.sqrt(S.phi.sum())); EN=S.en(Q); f=lambda s:S.sn(None,s,EN)[0]; z=f((0,0)); sh=[(r*np.cos(t),r*np.sin(t)) for t,r in zip(rng.uniform(0,6.283,240),rng.uniform(rmin,rmax,240))]; c=np.array([f(s).max() for s in sh[:200]]); i=int(z.argmax())
    e=[win[0][0]]+[x for w in win for x in w]; print('  used',S.n,'dropped',S.dropped,'days %.0f to %.0f'%(S.day.min(),S.day.max()),'depth %.2f'%dep); print('  S/N %.2f; 200 shifts median %.2f max %.2f p %.4f'%(z.max(),np.median(c),c.max(),(1+(c>=z.max()).sum())/201),season(S,Q[i],sorted(set(x for w in win for x in w))),'filters',{k:int((S.filt==k).sum()) for k in ('zg','zr','zi')},flush=True)
    for mag in (22.0,22.3):
        v=[]
        for s in sh[200:]: j=rng.integers(n); a,b=S.ab(*EN,s); a=a+10**(.4*(25-mag))*b*np.exp(-((EN[0]-EN[0][j])**2+(EN[1]-EN[1][j])**2)/2/1.6**2); v.append((a.sum(1)/np.sqrt(np.maximum(b.sum(1),1e-9))).max())
        print('  artificial r',mag,'median S/N %.1f, above all controls %.2f'%(np.median(v),(np.array(v)>max(4,c.max())).mean()))
    return S,Q[i]
if __name__=='__main__':
    a=sys.argv; w=list(map(float,a[3:])); predict(np.load(W+a[1]),json.load(open(W+a[2])),list(zip(w[::2],w[1::2])))
