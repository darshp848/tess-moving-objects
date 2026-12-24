src=open('cfs.py').read().split("pk=(np.nan")[0]; exec(src)
j=np.load('j21.npy')[:600]; q2=sky(j,[ep[0]],4.)[0]; e2=np.c_[(q2[0]-ra0)*c,q2[1]-de0]*3600; s2,x2=e2@u,e2@v; print('new place along %.1f +- %.1f, across %.1f +- %.1f'%(np.median(s2),s2.std(),np.median(x2),x2.std())); cs,cx=np.median(s2),np.median(x2)
K=np.genfromtxt('ls_cf.csv',delimiter=',',skip_header=1,usecols=(0,1,2)); p0=np.c_[(K[:,0]-ra0)*c,K[:,1]-de0]*3600+[.07,.11]; ks,kx=p0@u,p0@v
R0=[]
for h,(dE,dN) in zip(hd,mv): im=grid(h,dE,dN); R0.append(im-np.nanmedian(im))
R0=np.array(R0); M=np.nanmedian(R0,0); n=np.isfinite(R0).sum(0); from scipy.ndimage import binary_dilation; zp=26.09+2.5*np.log10(60.)
def ana(M,sgs=(2,3,5,10)):
    g=gaussian_filter(np.nan_to_num(M),1.5); sd=1.48*np.nanmedian(abs(g)); m=(n<2)|(M0g>5*sd0); 
    for q,x,r in zip(ks,kx,K[:,2]):
        if abs(q)<298 and abs(x)<60 and r<24: i=int((q-S_[0])/st); k=int((x-X_[0])/st); m[max(k-6,0):k+7,max(i-6,0):i+7]=True
    m=binary_dilation(m,iterations=5); w_=(~m).astype(float); A=np.where(m,0,np.nan_to_num(M)); bg=gaussian_filter(A,45/st)/np.maximum(gaussian_filter(w_,45/st),1e-3); A=(A-bg)*w_; o={}
    for s in sgs: v=gaussian_filter(w_,s/st); f_=gaussian_filter(A,s/st)/np.maximum(v,1e-3); f_[v<.4]=np.nan; o[s]=f_
    return o
g=gaussian_filter(np.nan_to_num(M),1.5); M0g=g; sd0=1.48*np.nanmedian(abs(g)); base=ana(M)
SX=SS-cs; reg=(abs(SX)<2.45*s2.std())&(abs(XX-cx)<4)
rng=np.random.default_rng(0)
for s,f_ in base.items():
    sel=np.isfinite(f_)&(abs(SX)<140); mu=np.median(f_[sel]); sd=1.4826*np.median(abs(f_[sel]-mu)); z=(f_-mu)/sd; q=np.where(reg,z,np.nan); i=np.unravel_index(np.nanargmax(q),q.shape); sid=[]
    for o in (-44,-36,-28,-20,20,28,36,44): sid.append(np.nanmax(np.where((abs(SX)<2.45*s2.std())&(abs(XX-cx-o)<4),z,np.nan)))
    print('sigma %d": best S/N %.1f at along %.0f across %.1f (predicted %.0f %.0f); parallel lines max %s'%(s,q[i],S_[i[1]],X_[i[0]],cs,cx,np.round(sid,1)),'usable share %.2f'%np.isfinite(f_[reg]).mean())
# injected comae: brightness proportional to 1/rho out to R (standard), and flat; mag at which the mean S/N gain is 5
for R_ in (5,10,15):
    rr=np.hypot(SS-cs,XX-cx); best=[]
    prof=np.where(rr<R_,1/np.maximum(rr,.5),0); prof/=prof.sum(); 
    for s in (2,3,5,10):
        f_=base[s]; sel=np.isfinite(f_)&(abs(SX)<140); sd=1.4826*np.median(abs(f_[sel]-np.median(f_[sel]))); G=[]
        for t in np.linspace(-90,90,13):
            P=np.where(np.hypot(SS-cs-t,XX-cx)<R_,1/np.maximum(np.hypot(SS-cs-t,XX-cx),.5),0); P/=P.sum(); F_=10**(-.4*(21-zp)); d=ana(M+P*F_,(s,))[s]-f_; G.append(np.nanmax(np.where(np.hypot(SS-cs-t,XX-cx)<3,d,np.nan)) if np.isfinite(np.where(np.hypot(SS-cs-t,XX-cx)<3,d,np.nan)).any() else 0)
        best.append((np.median(G)/sd,s))
    b=max(best); print('coma R %d": r 21 total gives S/N %.0f (sigma %d); S/N 5 at r %.1f'%(R_,b[0],b[1],21+2.5*np.log10(b[0]/5)))
np.savez('cfd.npz',f3=base[3],f5=base[5],M=M)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(3,1,figsize=(24,20))
for a,im,sc in ((ax[0],gaussian_filter(np.nan_to_num(M),1.5),sd0*4),(ax[1],base[2],None),(ax[2],base[5],None)):
    sc=sc or 1.48*np.nanmedian(abs(im))*4; a.imshow(im,origin='lower',extent=(S_[0],S_[-1],X_[0],X_[-1]),vmin=-sc/2,vmax=sc*1.5,cmap='gray_r'); a.set_xlim(cs-130,cs+130); a.set_ylim(-50,50); a.plot([cs-2.45*s2.std(),cs+2.45*s2.std()],[cx+5]*2,'r-'); a.plot([cs-2.45*s2.std(),cs+2.45*s2.std()],[cx-5]*2,'r-')
plt.tight_layout(); plt.savefig('cfd.png',dpi=50)
