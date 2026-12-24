from run import *
def inject(path):
    d,w,f,t=load(path)
    F,T=prep(f,t);V,D=paths(T,w)
    center,scale,num=null(F,D)
    rng=np.random.default_rng(23)
    Y,X=np.indices(f.shape[1:])
    plans=[]
    for k in rng.permutation(len(D))[:3000]:
        if np.linalg.norm(V[k])>3.3:continue
        pos=rng.integers(9,81,size=2)
        xx=pos+D[k]
        if np.isfinite(sample(F,xx)).mean()<.91:continue
        if any(np.min(np.linalg.norm(xx-other,axis=1))<6 for a,b,other in plans): continue
        plans.append((k,pos,xx))
        if len(plans)==6:break
    rows=[]
    for amp in [.4,.8,1.6]:
        test=f.copy()
        for k,pos,xx in plans:
            for i,u in enumerate(t):
                x,y=[np.interp(u,T,xx[:,a]) for a in range(2)]
                test[i]+=amp*np.exp(-((X-x)**2+(Y-y)**2)/1.28)
        testF,testT=prep(test,t)
        _,testD=paths(testT,w)
        for k,pos,xx in plans:
            z=sample(testF,testD[k]+pos)
            old=sample(F,xx)
            halves=[score(a)/scale for a in np.array_split(z,2)]
            zz=(score(z)-center)/scale
            rows.append(dict(amp=amp,idx=int(k),xy=pos.tolist(),original=(score(old)-center)/scale,score=zz,passes=bool(zz>=7 and min(halves)>.3*score(z)/scale and np.isfinite(z).mean()>=.78)))
    Path(path).with_suffix('.sensitivity.json').write_text(json.dumps(rows,indent=2))
    print(path,len(plans),[sum(r['passes'] for r in rows if r['amp']==a) for a in [.4,.8,1.6]],flush=True)
if __name__=='__main__':
    for p in sys.argv[1:]:inject(p)

