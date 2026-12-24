from stack import *
import warnings
warnings.filterwarnings('ignore',category=RuntimeWarning)
def mad(a,axis=None):
    return 1.4826*np.nanmedian(np.abs(a-np.nanmedian(a,axis=axis,keepdims=True)),axis=axis)
def prep(f,t):
    f=f.astype('f').copy()
    f-=np.nanmedian(f,axis=(1,2),keepdims=True)
    f-=np.nanmedian(f,axis=0)
    scale=mad(f,axis=(1,2))
    ok=(scale<np.nanmedian(scale)*2.3)&(scale>0)
    f,t=f[ok],t[ok]
    ref=np.stack([np.nanmedian(f[(abs(t-u)>=1.45)&(abs(t-u)<3.05)],axis=0) for u in t])
    f-=ref
    f-=np.nanmedian(f,axis=1,keepdims=True)
    f-=np.nanmedian(f,axis=2,keepdims=True)
    bad=~np.isfinite(f)
    f[bad]=0
    f=nd.gaussian_filter(f,(0,.76,.76))-nd.gaussian_filter(f,(0,3,3))
    rms=mad(f,axis=0)
    med=np.nanmedian(rms)
    f/=np.maximum(rms,.6*med)
    f/=np.maximum(mad(f,axis=(1,2)),.6)[:,None,None]
    f[bad|(rms>4*med)|(rms<=0)]=np.nan
    return np.clip(f,-6,6),t
def sample(F,X):
    n,h,w=F.shape
    x,y=np.rint(X).astype(int).T
    ix=(x>=2)&(x<w-2)&(y>=2)&(y<h-2)
    z=np.full(n,np.nan);z[ix]=F[np.where(ix)[0],y[ix],x[ix]]
    return z
def score(z):
    return np.nansum(z)/max(1,np.isfinite(z).sum())**.5
def null(F,D):
    rng=np.random.default_rng(72)
    r=[]
    for j in rng.integers(len(D),size=5000):
        z=sample(F,D[j]+rng.uniform([5,5],[F.shape[2]-5,F.shape[1]-5]))
        if np.isfinite(z).sum()>=.78*len(F):r.append(score(z))
    return [float(np.median(r)),float(mad(r)),len(r)]
def load(path):
    d=np.load(path,allow_pickle=False)
    w=WCS(Header.fromstring(str(d['wcs_header'].item()),sep='\n')).celestial
    tt=d['time'];q=d['quality'];f=d['flux']
    good=(q==0)&np.isfinite(tt)&np.isfinite(f[:,5:-5,5:-5]).any(axis=(1,2))
    ix=np.where(good)[0]
    bins=np.floor((tt[ix]-tt[ix].min())*8).astype(int)
    groups=[ix[bins==b] for b in np.unique(bins) if (bins==b).sum()>=max(1,.4*np.median(np.unique(bins,return_counts=True)[1]))]
    t=np.array([tt[j].mean() for j in groups])
    return d,w,np.stack([np.nanmean(f[j],axis=0) for j in groups]),t
def run(path):
    d,w,f,t=load(path)
    print(path,f.shape,t.min(),t.max(),w.pixel_scale_matrix,flush=True)
    F,T=prep(f,t);V,D=paths(T,w)
    out=dict(nbins=len(T),paths=len(V),shape=list(F.shape),midtime=float((T.min()+T.max())/2))
    center,scale,num=null(F,D)
    out['reference']=[center,scale,num]
    def evaluate(X):
        z=sample(F,X)
        return dict(z=float((score(z)-center)/scale),coverage=int(np.isfinite(z).sum()),segments=[round(float(score(v)/scale),2) for v in np.array_split(z,6)])
    if 'x' in d:
        idx=np.isfinite(d['time']+d['x']+d['y'])
        xy=np.stack([np.interp(T,d['time'][idx],d[k][idx]) for k in ['x','y']],axis=1)
        out['known']=evaluate(xy)
        out['known']['start_end']=xy[[0,-1]].tolist()
        out['known']['velocity']=np.polyfit(T,xy,1)[0].tolist()
        print(out['known'],flush=True)
    j=500
    pos=np.array([F.shape[2]//2,F.shape[1]//2])
    xx=D[j]+pos
    test=f.copy()
    Y,X=np.indices(f.shape[1:])
    amp=4*float(np.nanmedian(mad(np.diff(f,axis=0),axis=(1,2))))/np.sqrt(2)
    for k,u in enumerate(t):
        x,y=[np.interp(u,T,xx[:,a]) for a in range(2)]
        test[k]+=amp*np.exp(-((X-x)**2+(Y-y)**2)/1.28)
    testF,testT=prep(test,t)
    _,testD=paths(testT,w)
    inds=np.where(np.linalg.norm(V-V[j],axis=1)<.4)[0]
    rr=scan(testF,testD[inds]);r=rr[rr[:,0].argmax()]
    out['injection']=dict(peak_per_bin=float(amp),expected=pos.tolist(),found=r[1:3].tolist(),score=float((r[0]-center)/scale))
    print(out['injection'],flush=True)
    for label,sgn in [('forward',1),('reverse',-1)]:
        R=scan(F,D*sgn)
        best=[]
        for i in np.argsort(-R[:,0]):
            if R[i,0]<=0:break
            pos=R[i,1:3]
            if any(np.linalg.norm(pos-r['xy'])<4 for r in best):continue
            rec=evaluate(pos+D[i]*sgn)
            rec.update(xy=pos.tolist(),v=(sgn*V[i]).tolist(),sky=w.all_pix2world([pos],0)[0].tolist(),idx=int(i))
            if 'x' in d:rec['known_dist']=float(np.median(np.linalg.norm(pos+D[i]*sgn-xy,axis=1)))
            best.append(rec)
            if len(best)>=20 and rec['z']<7:break
        out[label]=best
        print(label,best[:1],flush=True)
    Path(path).with_suffix('.results.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':
    for p in sys.argv[1:]:run(p)

