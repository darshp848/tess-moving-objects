"""Object V: sum of the difference images along a grid of motions, star-shape filter, S/N scaled on empty places; same for reversed
motions and other regions. usage: v_search.py DIR"""
import sys,json,numpy as np; from scipy.ndimage import shift,fourier_shift,map_coordinates; from scipy.signal import fftconvolve
from numpy.fft import rfft2,irfft2
D=sys.argv[1]; z=np.load(D+"/prep.npz"); I,Df,V,t,med,gw,gn,G=[z[k] for k in("I","D","V","t","med","gw","gn","G")]; N=I.shape[1]; H=N//2; T0=float(t.mean()); hr=(t-T0)*24
# star shape from the median picture
S=[]
for w,n,g in zip(gw,gn,G):
    x,y=w+H,n+H
    if 14.5<g<17.5 and 20<x<N-20 and 20<y<N-20 and (np.hypot(gw-w,gn-n)<14).sum()==1:
        i,j=int(round(x)),int(round(y)); c=shift(med[j-15:j+16,i-15:i+16].astype(float),(j-y,i-x),order=3); yy,xx=np.mgrid[-15:16,-15:16]; r=np.hypot(xx,yy); c-=np.median(c[r>11]); S.append(c/c[r<10].sum())
S=np.array(S); psf=np.median(S,0)*np.clip((14-r)/3,0,1); psf/=psf.sum(); np.save(D+"/psf.npy",psf); print("psf stars",len(S),"fwhm %.2f arcsec"%(2*np.sqrt((psf>psf.max()/2).sum()/np.pi)))
# fixed sources: weight zero where the median picture is brighter than 12 counts (zero point 27); smooth rest of the sky taken away
from scipy.ndimage import binary_dilation
import sep
dm=med-sep.Background(med.astype("f4").copy(order="C"),bw=60,bh=60).back(); core=dm>12; wide=dm>150; MASK=binary_dilation(core,iterations=1)|binary_dilation(wide,iterations=3); print("masked share %.3f"%MASK.mean())
for k in range(len(Df)):
    d=Df[k].copy(order="C"); Df[k]=d-sep.Background(d,mask=MASK|(V[k]>1e10),bw=40,bh=40).back()
W=np.where(MASK,0,1/V); A=np.array([fftconvolve(d*w,psf[::-1,::-1],"same") for d,w in zip(Df,W)]).astype("f4"); B=np.array([fftconvolve(w,(psf**2)[::-1,::-1],"same") for w in W]).astype("f4"); B[B<0]=0
np.savez(D+"/ab.npz",A=A,B=B)
yy,xx=np.mgrid[:N,:N]
def at(a,dx,dy): # bilinear shift: value at position + (dx,dy)
    i,j=int(np.floor(dx)),int(np.floor(dy)); f,g=dx-i,dy-j; r=lambda p,q:np.roll(a,(-q,-p),(0,1)); return (1-f)*(1-g)*r(i,j)+f*(1-g)*r(i+1,j)+(1-f)*g*r(i,j+1)+f*g*r(i+1,j+1)
def stack(vw,vn,sel=slice(None)):
    a=np.zeros((N,N),"f4"); b=np.zeros((N,N),"f4")
    for k in np.arange(len(t))[sel]: a+=at(A[k],vw*hr[k],vn*hr[k]); b+=at(B[k],vw*hr[k],vn*hr[k])
    return a,b
edge=45; full=np.median(B.sum(0)[H-100:H+100,H-100:H+100]); inn=(xx>edge)&(xx<N-edge)&(yy>edge)&(yy<N-edge)
from scipy.ndimage import maximum_filter
bright=np.zeros((N,N),bool)
for w,n,g in zip(gw,gn,G):
    if g<19.5: bright|=np.hypot(xx-H-w,yy-H-n)<(4+2.0*max(0,17-g))
def run(vws,vns):
    best=np.full((N,N),-9.,"f4"); arg=np.zeros((N,N,2),"f4"); L=[]
    for vw in vws:
        for vn in vns:
            a,b=stack(vw,vn); okb=(b>.45*full)&inn; s=np.where(okb,a/np.sqrt(np.maximum(b,1e-12)),0); q=s[okb]; sg=1.4826*np.median(abs(q-np.median(q))); s=np.where(okb,(s-np.median(q))/sg,-9); L.append(sg); m=s>best; best[m]=s[m]; arg[m]=(vw,vn)
    return best,arg,np.mean(L)
def peaks(best,arg,lim):
    m=(maximum_filter(best,9)==best)&(best>lim); q=[(float(best[j,i]),int(i-H),int(j-H),float(arg[j,i,0]),float(arg[j,i,1])) for j,i in np.argwhere(m)]; return sorted(q)[::-1]
if __name__=="__main__":
    vw,vn=np.arange(8,18.1,1),np.arange(0,9.1,1); out={}
    for name,(a,b) in dict(forward=(vw,vn),reversed_=(-vw,-vn),mirror_ns=(vw,-vn),mirror_ew=(-vw,vn)).items():
        bst,arg,sg=run(a,b); P=peaks(bst,arg,4.0); r=np.hypot(xx-H,yy-H)<=60; c=max([p[0] for p in P if np.hypot(p[1],p[2])<=60]+[0]); 
        cen=[(x,y) for x in range(-315,316,45) for y in range(-315,316,45) if np.hypot(x,y)>=120]; top=[float(bst[np.hypot(xx-H-x,yy-H-y)<=60].max()) for x,y in cen]
        out[name]=dict(scale=float(sg),best_in_place=c,peaks_place=[p for p in P if np.hypot(p[1],p[2])<=63][:5],peaks_field=P[:12],regions=len(cen),regions_max=sorted(top)[::-1][:15],regions_median=float(np.median(top))); print(name,"scale %.2f"%sg,"in place",[tuple(round(v,1) for v in p) for p in out[name]["peaks_place"]],"\n   field",[tuple(round(v,1) for v in p) for p in P[:10]],"\n   regions",len(cen),"max",[round(v,1) for v in out[name]["regions_max"]],"median %.1f"%out[name]["regions_median"],flush=True)
    json.dump(dict(T0=T0,**out),open(D+"/search.json","w"),indent=1)
