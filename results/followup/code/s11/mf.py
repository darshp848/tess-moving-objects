from ap import *
from scipy.signal import fftconvolve
EXP=dict(g=21.05,r=20.55,i=20.35,z=20.25,Y=20.2)
def amp(F,fw,ex,B0=60):
    s=fw/2.355; r=np.arange(-B0,B0+PX/2,PX); X,Y=np.meshgrid(r,r); R=np.hypot(X,Y); P=np.exp(-R**2/2/s**2)/(2*np.pi*s*s)*ex; P[R>B0]=0; B=(R<B0).astype(float); g=F.good.astype(float); V=np.where(F.good,F.V-np.median(F.V[F.good]),0); c=lambda a,b:fftconvolve(a,b,'same'); n=c(g,B); sp=c(g,P); spp=c(g,P*P); sv=c(V,B); spv=c(V,P); det=spp-sp*sp/np.maximum(n,1); ok=spp/(P*P).sum()>.35; return np.where(ok,(spv-sp*sv/np.maximum(n,1))/np.maximum(det,1e-30),np.nan)
def measure(F,mag,widths=(1.3,5,10,15),rad=4.,x=0,y=0,seed=5,box=95):
    out={}; g=F.g; w=int(rad/PX); jj,ii=np.mgrid[-w:w+1,-w:w+1]; dk=jj**2+ii**2<=w*w
    for fw in widths:
        A=amp(F,fw,10**(-.4*(mag-22.5))); q=(np.abs(F.X)<box)&(np.abs(F.Y)<box)&np.isfinite(A); a=A[q]; md=np.median(a); s=1.48*np.median(np.abs(a-md)); Z=(A-md)/s
        def pk(px,py):
            i,j=int(round((px+HALF)/PX)),int(round((py+HALF)/PX)); z=np.where(dk,Z[j-w:j+w+1,i-w:i+w+1],np.nan); 
            if np.isfinite(z).sum()<.4*dk.sum(): return np.nan,0,0
            k=np.unravel_index(np.nanargmax(z),z.shape); return z[k],(k[1]-w)*PX,(k[0]-w)*PX
        v=pk(x,y); rng=np.random.default_rng(seed); c=[]; t=0
        while len(c)<300 and t<3000:
            t+=1; p=rng.uniform(-box,box,2)
            if np.hypot(p[0]-x,p[1]-y)<20: continue
            u=pk(*p)[0]
            if np.isfinite(u): c.append(u)
        c=np.array(c); out[fw]=dict(sn=round(float(v[0]),1),A=round(float(v[0]*s),2),sA=round(float(s),3),off=[round(v[1],1),round(v[2],1)],p=round(float((1+(c>=v[0]).sum())/(1+len(c))),4),c99=round(float(np.percentile(c,99)),1))
    return out
