# 2021-02-20: injections that carry the cosmic-ray mask of the real source with them
import numpy as np; from measA import LIST,wcen,V2; import measB as B; from scipy.ndimage import gaussian_filter
k,ccd=LIST[7]; v=V2[k]; F=B.Frame(ccd); r,F,P,R=B.one(k,ccd,v['ra_deg'],v['dec_deg'],F,True); h=B.H; X0,Y0=int(np.floor(r['x']+.5)),int(np.floor(r['y']+.5)); m=F.bad[Y0-h:Y0+h+1,X0-h:X0+h+1].copy(); fx,fy=r['x']-X0,r['y']-Y0; rng=np.random.default_rng(7); I=[]; sig=F.f/2.355
while len(I)<200:
    X,Y=int(rng.uniform(60,1980)),int(rng.uniform(500,2300)); sl=np.s_[Y-h:Y+h+1,X-h:X+h+1]
    if F.bad[sl].any() or gaussian_filter(F.a[sl],sig)[h-6:h+7,h-6:h+7].max()*np.sqrt(4*np.pi)*sig*np.sqrt(F.ivm)>4: continue
    a0,iv0,b0=F.a[sl].copy(),F.iv[sl].copy(),F.bad[sl].copy(); mod=np.clip(P.at(fx,fy),0,None)*r['flux']; F.a[sl]+=mod+rng.normal(size=mod.shape)*np.sqrt(mod/F.gain); F.a[sl][m]+=2000; F.iv[sl]=np.where(m,0,iv0); F.bad[sl]=m
    a=wcen(F.a,~F.bad,X+fx,Y+fy,sig); b=B.psffit(F,P,X+fx,Y+fy); F.a[sl],F.iv[sl],F.bad[sl]=a0,iv0,b0; I.append((a[0]-X-fx,a[1]-Y-fy,b[0]-X-fx,b[1]-Y-fy))
I=np.array(I)*.263; print('order: A x(N) A y(E) B x B y; median',np.median(I,0).round(4),'+-',(I.std(0)/14).round(4),'scatter',(1.48*np.median(abs(I-np.median(I,0)),0)).round(4))
