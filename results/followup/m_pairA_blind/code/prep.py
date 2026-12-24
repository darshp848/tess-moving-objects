from pipe import *
import pickle,sys,os,time
L=json.load(open('lists.json'))
for k in (sys.argv[1:] or L):
    while not os.path.exists(f'ready_{k}'): time.sleep(1)
    t0=time.time(); c=load(k); sci=[];TF=[];names=[]
    for f in sorted(glob.glob(f'cut/{k}__*.npz')):
        n=str(np.load(f)['name'])
        I=Im(f,c,k)
        if not I.ok: print('  not usable',k,n,I.ccd,'stars',getattr(I,'nstar',None),flush=True); continue
        print('  ',k,'SCI' if n==k else 'tmp',n,I.ccd,I.band,'stars',I.nstar,'rms"',I.rms,'shift"',I.shift0.round(3),'fwhm" %.2f'%I.fwhm,'flux scatter %.3f'%I.scerr,'5sig mag %.2f'%(22.5-2.5*np.log10(5*I.sig*I.sc/np.sqrt((I.psf**2).sum()))),flush=True)
        if n==k: sci.append(I)
        else:
            TF.append([samp(I,m) for m in I.maps()]); names.append(n); I.raw=I.d=None
    un=sorted(set(names)); M=[]
    for n in un:   # merge CCDs of one exposure
        X=None
        for a,b in zip(names,TF):
            if a==n: X=b if X is None else [np.where(np.isfinite(p),p,q) for p,q in zip(X,b)]
        M.append(X)
    M=np.array(M); N=np.isfinite(M[:,0]).sum(0); f=np.where(N>2,1.2533,1.)
    Ft=np.nanmedian(M[:,0],0); Et=f*np.sqrt(np.nansum(M[:,1]**2,0))/np.maximum(N,1); Nb=np.isfinite(M[:,2]).sum(0); Bt=np.nanmedian(M[:,2],0); Ebt=np.where(Nb>2,1.2533,1.)*np.sqrt(np.nansum(M[:,3]**2,0))/np.maximum(Nb,1)
    sci.sort(key=lambda I:-np.isfinite(I.raw).mean()); sm=starmask(sci[0]); A,B,norm,X=snmaps(sci,Ft,Et,Bt,Ebt,sm)
    for I in sci: del I.d
    pickle.dump(dict(sci=sci,Ft=Ft,Et=Et,Bt=Bt,Ebt=Ebt,sm=sm,norm=norm,N=N,A=A,B=B,F=X[0],E=X[1]),open(f'p_{k}.pkl','wb'))
    print(k,'templates',len(un),'median n',np.median(N),'norm',norm,'unmasked A %.2f B %.2f'%(np.isfinite(A).mean(),np.isfinite(B).mean()),'noise max/min A',np.nanmin(A).round(1),np.nanmax(A).round(1),'frac>4: %.5f'%np.nanmean(A>4),'%.0fs'%(time.time()-t0),flush=True)
