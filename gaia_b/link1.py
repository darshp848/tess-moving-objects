"""Second seed type: one pair plus one single detection from another visit (4 to TM days away), then the same growth as link.py.
usage: link1.py clean.npz tracklets.npz planets.npz out.npz [rev] [TM]"""
import sys,time,pickle,numpy as np,numba as nb
from link import *
from link import basis,fit,full,nvis
import tracklets
QG=1/np.linspace(1/5.0,1/31.5,64)
@nb.njit(cache=True)
def solve1(i1,j1,k,U,R,jd,qs,out,smax=1.):
    """distances from the motion at the pair and the place of the single: 2 equations, 2 unknowns. True if bound and in range"""
    ta=0.5*(jd[i1]+jd[j1]);T=jd[k]-ta;da=jd[j1]-jd[i1]; ua=np.empty(3);Ra=np.empty(3);E=np.empty((2,3))
    for q in range(3): ua[q]=0.5*(U[i1,q]+U[j1,q]);Ra[q]=0.5*(R[i1,q]+R[j1,q])
    basis(ua,E[0],E[1]); qa=qs;qb=qs;a=np.zeros(3);r=qs;A=np.empty((2,3));det=0.
    for it in range(3):
        for m in range(2):
            c0=0.;c1=0.;cc=0.
            for q in range(3):
                e=E[m,q]; c0+=e*ua[q]/T+e*(U[j1,q]-U[i1,q])/da; c1-=e*U[k,q]/T; cc-=e*((R[k,q]-Ra[q])/T-a[q]*T/2); cc+=e*(R[j1,q]-R[i1,q])/da
            A[m,0]=c0;A[m,1]=c1;A[m,2]=cc
        det=A[0,0]*A[1,1]-A[0,1]*A[1,0]
        if abs(det)<1e-14: return False
        qa=(-A[0,2]*A[1,1]+A[0,1]*A[1,2])/det;qb=(-A[0,0]*A[1,2]+A[1,0]*A[0,2])/det
        if qa<3. or qb<3. or qa>45 or qb>45: return False
        r=0.
        for q in range(3): a[q]=Ra[q]+qa*ua[q]; r+=a[q]**2
        r=np.sqrt(r)
        for q in range(3): a[q]*=-MU/r**3
    s=qa/abs(da)*SIG*1.42; sa=s*np.sqrt(A[0,1]**2+A[1,1]**2)/abs(det); sb=s*np.sqrt(A[0,0]**2+A[1,0]**2)/abs(det)
    # error of the difference qb-qa
    d0=(A[1,1]+A[1,0])/det*s;d1=(A[0,1]+A[0,0])/det*s; sd=np.sqrt(d0*d0+d1*d1)
    v2=0.;vr=0.
    for q in range(3):
        out[q]=Ra[q]+qa*ua[q]; out[3+q]=(R[k,q]+qb*U[k,q]-out[q])/T-a[q]*T/2; v2+=out[3+q]**2; vr+=out[3+q]*out[q]/r
    vt=np.sqrt(max(v2-vr*vr,0.)); ve=np.sqrt(2.05*MU/r)
    if r+3*sa<5.4 or r-3*sa>30.5 or sa>smax*r: return False
    if vt>ve*(1+3*sa/r) or abs(vr)>0.8*ve+3*sd/abs(T): return False
    return True
@nb.njit(parallel=True,cache=True)
def seeds1(I,J,U,R,jd,g,B,L,cs,ce,ct,TM,dg,cap,rhog,smax):
    n=len(I);cnt=np.zeros(n,np.int64);K=np.empty((n,cap),np.int32)
    for a in nb.prange(n):
        i=I[a];j=J[a];ta=0.5*(jd[i]+jd[j]);da=jd[j]-jd[i];ga=.5*(g[i]+g[j]);m=0;out=np.empty(6);u=np.empty(3);x=np.empty(3);v=np.empty(3)
        for c in range(np.searchsorted(ct,ta-TM),np.searchsorted(ct,ta+TM)):
            T=ct[c]-ta
            if abs(T)<3.: continue
            h=(cs[c]+ce[c])//2; pl=0.;pb=0.;have=False
            for z in range(len(rhog)):
                q=rhog[z];p=0.;r2=0.
                for y in range(3): x[y]=.5*(R[i,y]+R[j,y])+q*.5*(U[i,y]+U[j,y]);v[y]=(q*(U[j,y]-U[i,y])+R[j,y]-R[i,y])/da;p+=v[y]*U[i,y];r2+=x[y]**2
                r3=r2*np.sqrt(r2);d2=0.; vt2=0.
                for y in range(3): v[y]-=p*U[i,y]; vt2+=v[y]**2
                if vt2>2.4*MU/np.sqrt(r2): have=False; continue
                for y in range(3): x[y]+=v[y]*T-MU*x[y]/r3*T*T/2-R[h,y];d2+=x[y]**2
                d=np.sqrt(d2);b=np.degrees(np.arcsin(x[2]/d));l=np.degrees(np.arctan2(x[1],x[0]))
                w=(2*1.7*abs(T)*(0.074/da)+40+3*abs(T))/3600  # motion error, field crossing time, radial speed
                if have: b0=min(b,pb)-w;b1=max(b,pb)+w; l0=min(l,pl)-w;l1=max(l,pl)+w
                else: b0=b-w;b1=b+w;l0=l-w;l1=l+w
                pb=b;pl=l;first=not have;have=True
                if l1-l0>5: continue
                k0=cs[c]+np.searchsorted(B[cs[c]:ce[c]],b0);k1=cs[c]+np.searchsorted(B[cs[c]:ce[c]],b1)
                for k in range(k0,k1):
                    if L[k]<l0 or L[k]>l1 or abs(g[k]-ga)>dg: continue
                    if solve1(i,j,k,U,R,jd,q,out,smax):
                        dup=False
                        for e in range(max(0,m-60),min(m,cap)):
                            if K[a,e]==k: dup=True;break
                        if not dup:
                            if m<cap: K[a,m]=k
                            m+=1
        cnt[a]=m
    return cnt,K
@nb.njit(parallel=True,cache=True)
def run1(A,Kk,I,J,U,R,jd,g,Bl,cs,ce,ct,pos,gm,tp0,maxarea,area1,area2,gap1,gapmax,depth):
    N=len(A);IDX=-np.ones((N,120),np.int32);nn=np.zeros(N,np.int32);chi=np.full(N,1e30);S=np.zeros((N,6));KK=np.zeros(N,np.int32)
    for q in nb.prange(N):
        idx=np.empty(120,np.int64);idx[0]=I[A[q]];idx[1]=J[A[q]];idx[2]=Kk[q];s=np.empty(6)
        if not solve1(idx[0],idx[1],idx[2],U,R,jd,12.,s,9.): continue
        ta=.5*(jd[idx[0]]+jd[idx[1]]);k=int(round(((ta+jd[idx[2]])/2-tp0)/2));cov=np.zeros((6,6));dt=tp0+2.*k-ta;r=np.sqrt(s[0]**2+s[1]**2+s[2]**2)
        for z in range(3): x=s[z];s[z]+=s[3+z]*dt-MU*x/r**3*dt*dt/2;s[3+z]-=MU*x/r**3*dt
        c=fit(s,k,idx,3,U,R,jd,pos,gm,tp0,3,cov); r=np.sqrt(s[0]**2+s[1]**2+s[2]**2)
        if not c<9. or r<5.3 or r>31. or (s[3]**2+s[4]**2+s[5]**2)>3.*MU/r: continue
        # one more single within gap1 days in a small ellipse, else stop
        n=full(s,k,idx,3,U,R,jd,g,Bl,cs,ce,ct,pos,gm,tp0,cov,maxarea,area1,gap1,1)
        if n<5: continue
        n=full(s,k,idx,n,U,R,jd,g,Bl,cs,ce,ct,pos,gm,tp0,cov,maxarea,area2,gapmax,depth)
        if n<6: continue
        chi[q]=fit(s,k,idx,n,U,R,jd,pos,gm,tp0,2,cov);nn[q]=n;S[q]=s;KK[q]=k
        for a in range(n): IDX[q,a]=idx[a]
    return IDX,nn,chi,S,KK
def link1(d,ti,tj,pl,rev=False,TM=36.,dg=32,maxarea=2500.,area1=20000.,area2=100000.,gap1=60.,gapmax=250.,depth=4,verbose=True,sub=1,smax=1.):
    t0=time.time();U0,R0=frame(d,rev);jd0=d['jd'];b=np.degrees(np.arcsin(U0[:,2]));cs,ce=crossings(jd0)
    o=np.concatenate([s+np.argsort(b[s:e]) for s,e in zip(cs,ce)]);inv=np.empty(len(o),np.int64);inv[o]=np.arange(len(o))
    U=np.ascontiguousarray(U0[o]);R=np.ascontiguousarray(R0[o]);jd=jd0[o];g=d['g'][o].astype(np.float64);Bl=b[o];L=np.degrees(np.arctan2(U[:,1],U[:,0]));ct=np.array([np.median(jd[s:e]) for s,e in zip(cs,ce)])
    I=inv[ti][::sub];J=inv[tj][::sub];pos=np.ascontiguousarray(pl['pos']);gm=pl['gm'];tp0=float(pl['t0'])
    cap=300;cnt,K=seeds1(I,J,U,R,jd,g,Bl,L,cs,ce,ct,TM,dg,cap,QG,smax);c=np.minimum(cnt,cap)
    if verbose: print('pairs',len(I),'seeds',cnt.sum(),'cap hit',(cnt>cap).sum(),round(time.time()-t0),'s',flush=True)
    A=np.repeat(np.arange(len(I)),c);Kk=np.concatenate([K[a,:m] for a,m in enumerate(c) if m] or [np.zeros(0,int)]).astype(np.int64);res=[];CH=50000
    for x in range(0,len(A),CH):
        r=run1(A[x:x+CH],Kk[x:x+CH],I,J,U,R,jd,g,Bl,cs,ce,ct,pos,gm,tp0,maxarea,area1,area2,gap1,gapmax,depth);k=r[1]>=6;res.append([z[k] for z in r])
        if verbose and (x//CH)%4==0: print(' grown',x+CH,'of',len(A),'kept',sum(len(z[1]) for z in res),round(time.time()-t0),'s',flush=True)
    if not res: return []
    IDX,n,chi,Sx,KK=[np.concatenate([z[q] for z in res]) for q in range(5)]
    vis=np.array([nvis(jd,IDX[a,:int(n[a])]) for a in range(len(n))],int);order=np.lexsort((chi/np.maximum(2*n-6,1),-n,-vis));used=np.zeros(len(jd),bool);final=[]
    for a in order:
        ix=IDX[a,:int(n[a])]
        if used[ix].sum()>0.34*len(ix): continue
        used[ix]=True;r=np.linalg.norm(Sx[a,:3]);en=(Sx[a,3:]**2).sum()/2-MU/r
        final.append((int(n[a]),int(vis[a]),chi[a]/(2*n[a]-6),r,-MU/2/en,jd[ix].min(),np.ptp(jd[ix]),np.sort(o[ix]),Sx[a],int(KK[a])))
    return final
if __name__=='__main__':
    t=time.time();d=dict(np.load(sys.argv[1]));q=np.load(sys.argv[2]);pl=np.load(sys.argv[3]);rev=len(sys.argv)>5 and sys.argv[5]=='1';sub=int(sys.argv[6]) if len(sys.argv)>6 else 1
    F=link1(d,q['i'],q['j'],pl,rev,sub=sub);pickle.dump(F,open(sys.argv[4],'wb'));print('links by visits',np.bincount([f[1] for f in F]) if F else 0,round(time.time()-t),'s')
