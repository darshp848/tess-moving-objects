"""Pairs of one-date detections, 1.2 h to 6.5 h apart, that fit a bound object at 5.5 to 30 au.
usage: tracklets.py prep.npz out.npz [reverse=0] [dgmax=38]"""
import sys,time,numpy as np,numba as nb
MU=2.959122e-4*1.00134; EPS=np.radians(23.4392911); DAY=86400e9
def frame(d,rev=False):
    ra,dec=np.radians(d['ra']),np.radians(d['dec']); x,y,z=np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)
    u=np.c_[x,y*np.cos(EPS)+z*np.sin(EPS),-y*np.sin(EPS)+z*np.cos(EPS)]
    s=-1. if rev else 1.   # reversed parallax: Gaia mirrored through the barycentre
    return u,s*d['obs']
RHO=1/np.linspace(1/4.4,1/31.5,28)
@nb.njit
def fits(ui,uj,Ri,Rj,dt,rho,rlo,rhi):
    """bit mask of the trial distances at which the pair is a bound object inside the range"""
    n=0; lo=99.; hi=0.
    for q in rho:
        r2=0.;p=0.;w0=0.
        d=np.empty(3)
        for k in range(3):
            P=Ri[k]+q*ui[k]; r2+=P*P; d[k]=(q*(uj[k]-ui[k])+Rj[k]-Ri[k])/dt; p+=d[k]*ui[k]
        r=np.sqrt(r2)
        if r<rlo or r>rhi: continue
        w=0.
        for k in range(3): w+=(d[k]-p*ui[k])**2
        if w<=2*MU/r: n+=1; lo=min(lo,q); hi=max(hi,q)
    return n,lo,hi
@nb.njit(parallel=True,cache=True)
def pairs(u,R,jd,g,l,b,cs,ce,ct,rho,dgmax,rlo,rhi,cap,dtmax):
    nc=len(cs); cnt=np.zeros(nc,np.int64); I=np.empty((nc,cap),np.int32); J=np.empty((nc,cap),np.int32)
    for a in nb.prange(nc):
        m=0
        for c in range(a,nc):
            if ct[c]-ct[a]>0.32: break
            bs=b[cs[c]:ce[c]]
            for i in range(cs[a],ce[a]):
                rad=30.*24*0.31/3600; rad=min(rad,30.*max(0.,(ct[c]-ct[a]+0.02))*24/3600)
                lo=np.searchsorted(bs,b[i]-rad); hi=np.searchsorted(bs,b[i]+rad)
                cb=np.cos(np.radians(b[i]))
                for q in range(lo,hi):
                    j=cs[c]+q; dt=jd[j]-jd[i]
                    if dt<0.05 or dt>dtmax: continue
                    dl=(l[j]-l[i])*cb; s=np.sqrt(dl*dl+(b[j]-b[i])**2)*3600
                    if s>30.*24*dt or s<0.7 or abs(int(g[i])-int(g[j]))>dgmax: continue
                    n,_1,_2=fits(u[i],u[j],R[i],R[j],dt,rho,rlo,rhi)
                    if n and m<cap: I[a,m]=i;J[a,m]=j;m+=1
        cnt[a]=m
    return cnt,I,J
def crossings(jd):
    c=np.where(np.diff(jd)>1200/86400)[0]+1; return np.r_[0,c],np.r_[c,len(jd)]
def build(d,rev=False,dgmax=38,rlo=5.4,rhi=30.5,cap=400000,dtmax=0.2):
    u,R=frame(d,rev); jd=d['jd']; l=np.degrees(np.arctan2(u[:,1],u[:,0])); b=np.degrees(np.arcsin(u[:,2]))
    if l.max()-l.min()>300: l=(l+180)%360; l-=0
    cs,ce=crossings(jd); o=np.concatenate([s+np.argsort(b[s:e]) for s,e in zip(cs,ce)]); ct=np.array([np.median(jd[s:e]) for s,e in zip(cs,ce)])
    cnt,I,J=pairs(u[o],R[o],jd[o],d['g'][o],l[o],b[o],cs,ce,ct,RHO,dgmax,rlo,rhi,cap,dtmax)
    assert cnt.max()<cap,'cap reached'
    i=np.concatenate([o[I[a,:n]] for a,n in enumerate(cnt)]);j=np.concatenate([o[J[a,:n]] for a,n in enumerate(cnt)])
    return i,j
if __name__=='__main__':
    t=time.time(); d=dict(np.load(sys.argv[1])); rev=len(sys.argv)>3 and sys.argv[3]=='1'
    i,j=build(d,rev); np.savez(sys.argv[2],i=i,j=j); dt=(d['jd'][j]-d['jd'][i])*24
    h=np.histogram(dt,bins=[1.2,2.5,3.6,5,7])[0]; print('detections',len(d['jd']),'pairs',len(i),'by gap 1.8/-/4.2/6 h',h,round(time.time()-t),'s')
