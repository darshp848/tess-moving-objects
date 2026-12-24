"""Independent linker (session B). Written from the task text; session A's code was not read.
1. two tracklets from different visits: closed-form distances from the two sky motions, 2 left-over constraints
2. orbit fit with Sun and four planets to the 4 detections
3. grow outward in time: predict, take detections inside the error ellipse, refit
usage: link.py clean.npz tracklets.npz planets.npz out.npz [reverse=0]"""
import sys,time,numpy as np,numba as nb
from tracklets import frame,crossings,MU
C=173.144633; SIG=0.08/206264.806; AS=206264.806
@nb.njit(cache=True)
def acc(x,k,pos,gm,a):
    a[:]=0.
    for p in range(5):
        d0=pos[k,p,0]-x[0];d1=pos[k,p,1]-x[1];d2=pos[k,p,2]-x[2]; r2=d0*d0+d1*d1+d2*d2; f=gm[p]/(r2*np.sqrt(r2)); a[0]+=f*d0;a[1]+=f*d1;a[2]+=f*d2
@nb.njit(cache=True)
def walk(s,k,n,sgn,pos,gm,out):
    """RK4, step 4 days (planet table every 2 days), from table index k; out[m]=state at k+2*sgn*m"""
    h=4.*sgn; y=s.copy(); out[0]=y; a1=np.empty(3);a2=np.empty(3);a3=np.empty(3);a4=np.empty(3); x=np.empty(3)
    for m in range(n):
        acc(y[:3],k,pos,gm,a1)
        for q in range(3): x[q]=y[q]+h/2*y[3+q]
        acc(x,k+sgn,pos,gm,a2)
        for q in range(3): x[q]=y[q]+h/2*(y[3+q]+h/2*a1[q])
        acc(x,k+sgn,pos,gm,a3)
        for q in range(3): x[q]=y[q]+h*(y[3+q]+h/2*a2[q])
        acc(x,k+2*sgn,pos,gm,a4)
        for q in range(3):
            y[q]+=h*y[3+q]+h*h/6*(a1[q]+a2[q]+a3[q]); y[3+q]+=h/6*(a1[q]+2*a2[q]+2*a3[q]+a4[q])
        k+=2*sgn; out[m+1]=y
@nb.njit(cache=True)
def where(tab,ke,t0,kmin,t,x):
    """position at time t from table of states on the 4-day grid (Hermite)"""
    f=(t-t0)/4.; i=int(np.floor(f)); i=min(max(i,0),len(tab)-2); s=f-i; h=4.
    s2=s*s;s3=s2*s
    for q in range(3): x[q]=(2*s3-3*s2+1)*tab[i,q]+(s3-2*s2+s)*h*tab[i,3+q]+(3*s2-2*s3)*tab[i+1,q]+(s3-s2)*h*tab[i+1,3+q]
@nb.njit(cache=True)
def table(s,k,nb_,nf,pos,gm):
    B=np.empty((nb_+1,6));F=np.empty((nf+1,6)); walk(s,k,nb_,-1,pos,gm,B); walk(s,k,nf,1,pos,gm,F)
    T=np.empty((nb_+nf+1,6))
    for i in range(nb_+1): T[nb_-i]=B[i]
    T[nb_:]=F; return T
@nb.njit(cache=True)
def direc(tab,t0,t,R,u):
    x=np.empty(3); tau=0.
    for _ in range(2):
        where(tab,0,t0,0,t-tau,x)
        for q in range(3): u[q]=x[q]-R[q]
        d=np.sqrt(u[0]**2+u[1]**2+u[2]**2); tau=d/C
    where(tab,0,t0,0,t-tau,x)
    for q in range(3): u[q]=x[q]-R[q]
    d=np.sqrt(u[0]**2+u[1]**2+u[2]**2)
    for q in range(3): u[q]/=d
    return d
@nb.njit(cache=True)
def basis(u,e,n):
    c=np.sqrt(u[0]**2+u[1]**2); e[0]=-u[1]/c;e[1]=u[0]/c;e[2]=0.; n[0]=-u[2]*e[1];n[1]=u[2]*e[0];n[2]=u[0]*e[1]-u[1]*e[0]
@nb.njit(cache=True)
def span(tk,tp0,tlo,thi):
    return int(np.ceil((tk-tlo)/4))+1,int(np.ceil((thi-tk)/4))+1
STEP=np.array([1e-4,1e-4,1e-4,1e-6,1e-6,1e-6])
@nb.njit(cache=True)
def fit(s,k,idx,n,U,R,jd,pos,gm,tp0,nit,cov):
    """Gauss-Newton on n detections; returns chi2 (detections only). s changed in place, cov filled."""
    tk=tp0+2.*k; lo=1e18;hi=-1e18
    for a in range(n): lo=min(lo,jd[idx[a]]);hi=max(hi,jd[idx[a]])
    nb_,nf=span(tk,tp0,lo-0.5,hi+0.5); t0=tk-4.*nb_; r=np.empty(2*n); J=np.empty((2*n,6)); e=np.empty(3);nn=np.empty(3);u=np.empty(3); chi=1e30
    for it in range(nit+1):
        T=table(s,k,nb_,nf,pos,gm)
        for a in range(n):
            i=idx[a]; direc(T,t0,jd[i],R[i],u); basis(U[i],e,nn); r[2*a]=-(u@e)/SIG; r[2*a+1]=-(u@nn)/SIG
        chi=(r*r).sum()
        if it==nit: break
        for p in range(6):
            q=s.copy(); q[p]+=STEP[p]; T=table(q,k,nb_,nf,pos,gm)
            for a in range(n):
                i=idx[a]; direc(T,t0,jd[i],R[i],u); basis(U[i],e,nn); J[2*a,p]=(-(u@e)/SIG-r[2*a])/STEP[p]; J[2*a+1,p]=(-(u@nn)/SIG-r[2*a+1])/STEP[p]
        N=J.T@J; g=-(J.T@r)
        # weak prior: radial speed 0 +- circular speed
        rr=np.sqrt(s[0]**2+s[1]**2+s[2]**2); w=rr/MU; rv=(s[0]*s[3]+s[1]*s[4]+s[2]*s[5])/rr
        for a in range(3):
            g[3+a]-=w*rv*s[a]/rr
            for b in range(3): N[3+a,3+b]+=w*s[a]*s[b]/rr**2
        D=np.sqrt(np.diag(N)); 
        for a in range(6):
            for b in range(6): N[a,b]/=D[a]*D[b]
            N[a,a]+=1e-11
        inv=np.linalg.inv(N); dx=inv@(g/D)/D
        m=np.sqrt((dx[:3]**2).sum())
        if not np.isfinite(m): return 1e30
        if m>3: dx*=3/m
        s+=dx
        for a in range(6):
            for b in range(6): cov[a,b]=inv[a,b]/(D[a]*D[b])
        rr=np.sqrt(s[0]**2+s[1]**2+s[2]**2)
        if rr<3 or rr>60: return 1e30
    return chi
@nb.njit(cache=True)
def solve2(i1,j1,i2,j2,U,R,jd,out):
    """distances at two visits from the two sky motions. returns chi2 (2 dof)"""
    ta=0.5*(jd[i1]+jd[j1]);tb=0.5*(jd[i2]+jd[j2]);T=tb-ta; da=jd[j1]-jd[i1];db=jd[j2]-jd[i2]
    ua=np.empty(3);ub=np.empty(3);wa=np.empty(3);wb=np.empty(3);Va=np.empty(3);Vb=np.empty(3);Ra=np.empty(3);Rb=np.empty(3)
    for q in range(3):
        ua[q]=0.5*(U[i1,q]+U[j1,q]);ub[q]=0.5*(U[i2,q]+U[j2,q]);wa[q]=(U[j1,q]-U[i1,q])/da;wb[q]=(U[j2,q]-U[i2,q])/db
        Va[q]=(R[j1,q]-R[i1,q])/da;Vb[q]=(R[j2,q]-R[i2,q])/db;Ra[q]=0.5*(R[i1,q]+R[j1,q]);Rb[q]=0.5*(R[i2,q]+R[j2,q])
    E=np.empty((4,3)); basis(ua,E[0],E[1]); basis(ub,E[2],E[3])
    qa=12.;qb=12.;chi=1e30; a=np.zeros(3); r=12.
    for it in range(4):
        # rows: e.( qa*wa + Va - V ) = 0 with V=(Pb-Pa)/T -+ a T/2
        M00=0.;M01=0.;M11=0.;g0=0.;g1=0.; A=np.empty((4,3))
        for m in range(4):
            e=E[m]; sg=-1. if m<2 else 1.
            c0=0.;c1=0.;cc=0.
            for q in range(3):
                c0+=e[q]*ua[q]/T; c1-=e[q]*ub[q]/T; cc-=e[q]*((Rb[q]-Ra[q])/T+sg*a[q]*T/2)
                if m<2: c0+=e[q]*wa[q]; cc+=e[q]*Va[q]
                else: c1+=e[q]*wb[q]; cc+=e[q]*Vb[q]
            s=(qa/da if m<2 else qb/db)*SIG*1.42; w=1/s
            A[m,0]=c0*w;A[m,1]=c1*w;A[m,2]=cc*w
            M00+=A[m,0]**2;M01+=A[m,0]*A[m,1];M11+=A[m,1]**2;g0-=A[m,0]*A[m,2];g1-=A[m,1]*A[m,2]
        det=M00*M11-M01*M01
        if det<=0: return 1e30
        qa=(M11*g0-M01*g1)/det;qb=(M00*g1-M01*g0)/det
        chi=0.
        for m in range(4): chi+=(A[m,0]*qa+A[m,1]*qb+A[m,2])**2
        if qa<3.5 or qb<3.5 or qa>40 or qb>40: return 1e30
        if it==0 and chi>1e5: return 1e30
        r=0.
        for q in range(3): a[q]=0.5*(Ra[q]+Rb[q]+qa*ua[q]+qb*ub[q]); r+=a[q]**2
        r=np.sqrt(r)
        for q in range(3): a[q]*=-MU/r**3
    v2=0.
    for q in range(3):
        out[q]=0.5*(Ra[q]+Rb[q]+qa*ua[q]+qb*ub[q])-a[q]*T*T/8; out[3+q]=(Rb[q]+qb*ub[q]-Ra[q]-qa*ua[q])/T; v2+=out[3+q]**2
    # radial speed is poorly known over a short gap: bound test on the tangential speed only
    vr=0.
    for q in range(3): vr+=out[3+q]*out[q]/r
    vt2=v2-vr*vr
    sq=np.sqrt((M00+M11+2*abs(M01))/det)
    if r+3*sq<5.3 or r-3*sq>31 or (sq<0.25*r and np.sqrt(vt2)>np.sqrt(2.1*MU/r)*(1+4*sq/r)) or abs(vr)>np.sqrt(2.1*MU/r)+4*sq/T: return 1e30
    return chi
@nb.njit(parallel=True,cache=True)
def quantities(I,J,U,R,jd):
    """per pair: u(0:3) R(3:6) e(6:9) n(9:12), then e.w n.w e.V n.V, gap, mean time"""
    Q=np.empty((len(I),18))
    for a in nb.prange(len(I)):
        i=I[a];j=J[a];d=jd[j]-jd[i];e=np.empty(3);n=np.empty(3);u=np.empty(3)
        for q in range(3): u[q]=.5*(U[i,q]+U[j,q]);Q[a,q]=u[q];Q[a,3+q]=.5*(R[i,q]+R[j,q])
        basis(u,e,n);x0=0.;x1=0.;x2=0.;x3=0.
        for q in range(3):
            Q[a,6+q]=e[q];Q[a,9+q]=n[q];w=(U[j,q]-U[i,q])/d;v=(R[j,q]-R[i,q])/d;x0+=e[q]*w;x1+=n[q]*w;x2+=e[q]*v;x3+=n[q]*v
        Q[a,12]=x0;Q[a,13]=x1;Q[a,14]=x2;Q[a,15]=x3;Q[a,16]=d;Q[a,17]=.5*(jd[i]+jd[j])
    return Q
@nb.njit(cache=True,fastmath=True)
def quick(A,B,T):
    """first step of solve2 without acceleration, scalars only. False only when solve2 would certainly reject"""
    D0=(B[3]-A[3])/T;D1=(B[4]-A[4])/T;D2=(B[5]-A[5])/T
    a0=A[12];a1=A[13];b0=-(A[6]*B[0]+A[7]*B[1]+A[8]*B[2])/T;b1=-(A[9]*B[0]+A[10]*B[1]+A[11]*B[2])/T
    c0=A[14]-(A[6]*D0+A[7]*D1+A[8]*D2);c1=A[15]-(A[9]*D0+A[10]*D1+A[11]*D2)
    a2=(B[6]*A[0]+B[7]*A[1]+B[8]*A[2])/T;a3=(B[9]*A[0]+B[10]*A[1]+B[11]*A[2])/T;b2=B[12];b3=B[13]
    c2=B[14]-(B[6]*D0+B[7]*D1+B[8]*D2);c3=B[15]-(B[9]*D0+B[10]*D1+B[11]*D2)
    k=1/(12.*SIG*1.42);wa=(A[16]*k)**2;wb=(B[16]*k)**2
    M00=wa*(a0*a0+a1*a1)+wb*(a2*a2+a3*a3);M01=wa*(a0*b0+a1*b1)+wb*(a2*b2+a3*b3);M11=wa*(b0*b0+b1*b1)+wb*(b2*b2+b3*b3)
    g0=-wa*(a0*c0+a1*c1)-wb*(a2*c2+a3*c3);g1=-wa*(b0*c0+b1*c1)-wb*(b2*c2+b3*c3);det=M00*M11-M01*M01
    if det<=0: return False
    x=(M11*g0-M01*g1)/det;y=(M00*g1-M01*g0)/det
    if x<3.5 or y<3.5 or x>40 or y>40: return False
    chi=wa*((a0*x+b0*y+c0)**2+(a1*x+b1*y+c1)**2)+wb*((a2*x+b2*y+c2)**2+(a3*x+b3*y+c3)**2)
    return chi<=1e5
@nb.njit(parallel=True,cache=True)
def seeds(I,J,tt,U,R,jd,g,Tmin,Tmax,cmax,dgmax,cap,first):
    n=len(I); cnt=np.zeros(n,np.int64); K=np.empty((n,cap),np.int32); tested=np.zeros(n,np.int64); Q=quantities(I,J,U,R,jd); gm=np.empty(n,np.float32)
    H=np.empty((n,4),np.float32)      # hot columns for the first cuts
    for a in nb.prange(n):
        for q in range(3): H[a,q]=Q[a,q]
        H[a,3]=0.5*(int(g[I[a]])+int(g[J[a]]))
    for a in nb.prange(n): gm[a]=0.5*(int(g[I[a]])+int(g[J[a]]))
    for a in nb.prange(n):
        out=np.empty(6);m=0;ts=0;b=np.searchsorted(tt,tt[a]+Tmin); A=Q[a]; ga=gm[a]
        while b<n and tt[b]<tt[a]+Tmax:
            if abs(H[b,3]-ga)<=dgmax:
                T=tt[b]-tt[a]; lim=min(0.35,(500.*T+1500)/AS); d2=(H[a,0]-H[b,0])**2+(H[a,1]-H[b,1])**2+(H[a,2]-H[b,2])**2
                if d2<lim*lim:
                    ts+=1
                    if quick(A,Q[b],T) and solve2(I[a],J[a],I[b],J[b],U,R,jd,out)<cmax:
                        if m<cap: K[a,m]=b
                        m+=1
            b+=1
        cnt[a]=m;tested[a]=ts
    return cnt,K,tested
@nb.njit(cache=True)
def grow(s,k,idx,n,U,R,jd,g,B,cs,ce,ct,pos,gm,tp0,cov,maxarea,used,gapmax,stats):
    """outward growth; U sorted by latitude B inside each crossing cs:ce"""
    e=np.empty(3);nn=np.empty(3);u=np.empty(3);u2=np.empty(3)
    nc=len(cs); done=np.zeros(nc,np.uint8); gm0=0.
    for a in range(n): gm0+=g[idx[a]]
    gm0/=n
    for rnd in range(400):
        lo=1e18;hi=-1e18
        for a in range(n): lo=min(lo,jd[idx[a]]);hi=max(hi,jd[idx[a]])
        # nearest unsearched crossing to the arc
        best=-1;bd=1e18
        for c in range(nc):
            if done[c]: continue
            x=max(lo-ct[c],ct[c]-hi,0.)
            if x<bd: bd=x;best=c
        if best<0 or bd>gapmax: break
        # search all crossings within 2.5 days of it with one orbit table
        tb=ct[best]; tk=tp0+2.*k; nb_,nf=span(tk,tp0,min(tb-3,tk),max(tb+3,tk)); t0=tk-4.*nb_
        T=table(s,k,nb_,nf,pos,gm); TT=np.empty((6,len(T),6))
        for p in range(6):
            q=s.copy();q[p]+=STEP[p];TT[p]=table(q,k,nb_,nf,pos,gm)
        n0=n; big=False
        for c in range(nc):
            if done[c] or abs(ct[c]-tb)>2.5: continue
            t=ct[c]; m=(cs[c]+ce[c])//2; d=direc(T,t0,t,R[m],u); basis(u,e,nn); S00=0.;S01=0.;S11=0.; j=np.empty((2,6))
            for p in range(6):
                direc(TT[p],t0,t,R[m],u2); j[0,p]=(u2@e)/STEP[p]; j[1,p]=(u2@nn)/STEP[p]
            for a in range(6):
                for b in range(6): S00+=j[0,a]*cov[a,b]*j[0,b];S01+=j[0,a]*cov[a,b]*j[1,b];S11+=j[1,a]*cov[a,b]*j[1,b]
            S00=S00*1.3+2*SIG**2;S11=S11*1.3+2*SIG**2;S01*=1.3
            det=S00*S11-S01**2; area=np.pi*16*np.sqrt(max(det,0.))*AS**2
            if not (area<maxarea) or S11>(0.03)**2 or S00>0.05**2: big=True; continue
            done[c]=1
            lat=np.degrees(np.arcsin(u[2])); w=np.degrees(4*np.sqrt(S11))+0.02
            x0=cs[c]+np.searchsorted(B[cs[c]:ce[c]],lat-w);x1=cs[c]+np.searchsorted(B[cs[c]:ce[c]],lat+w)
            bi=-1;bc=16.
            for i in range(x0,x1):
                if abs((U[i]-u)@e)>5*np.sqrt(S00)+4e-4 or abs(g[i]-gm0)>50: continue
                direc(T,t0,jd[i],R[i],u2); de=(U[i]-u2)@e; dn=(U[i]-u2)@nn; ch=(S11*de*de-2*S01*de*dn+S00*dn*dn)/det
                if ch<bc: bc=ch;bi=i
            if bi>=0:
                dup=False
                for a in range(n):
                    if idx[a]==bi or abs(jd[idx[a]]-jd[bi])<0.02: dup=True
                if not dup and n<len(idx): idx[n]=bi;n+=1;stats[0]+=area
        if big and n==n0:
            for c in range(nc):
                if abs(ct[c]-tb)<=2.5: done[c]=1
        if n>n0:
            sv=s.copy(); chi=fit(s,k,idx,n,U,R,jd,pos,gm,tp0,3,cov)
            if chi>9.*(2*n-5) or not np.isfinite(chi):
                s[:]=sv; n=n0; fit(s,k,idx,n,U,R,jd,pos,gm,tp0,1,cov)
    return n
@nb.njit(cache=True)
def options(s,k,idx,n,U,R,jd,g,B,cs,ce,ct,pos,gm,tp0,cov,maxarea,gapmax,opt):
    """single detections in larger error ellipses, nearest crossings first; returns how many were written to opt"""
    e=np.empty(3);nn=np.empty(3);u=np.empty(3);u2=np.empty(3); lo=1e18;hi=-1e18;gm0=0.
    for a in range(n): lo=min(lo,jd[idx[a]]);hi=max(hi,jd[idx[a]]);gm0+=g[idx[a]]/n
    gap=np.empty(len(cs))
    for c in range(len(cs)): gap[c]=max(lo-ct[c],ct[c]-hi,0.)
    o=np.argsort(gap); tk=tp0+2.*k; far=0.
    for c in o:
        if gap[c]>gapmax: break
        far=gap[c]
    nb_,nf=span(tk,tp0,lo-far-3,hi+far+3); t0=tk-4.*nb_; T=table(s,k,nb_,nf,pos,gm); TT=np.empty((6,len(T),6))
    for p in range(6):
        q=s.copy();q[p]+=STEP[p];TT[p]=table(q,k,nb_,nf,pos,gm)
    m=0; j=np.empty((2,6))
    for c in o:
        if gap[c]>gapmax or m>=len(opt): break
        if gap[c]<2.: continue
        t=ct[c]; h=(cs[c]+ce[c])//2; direc(T,t0,t,R[h],u); basis(u,e,nn); S00=0.;S01=0.;S11=0.
        for p in range(6):
            direc(TT[p],t0,t,R[h],u2); j[0,p]=(u2@e)/STEP[p]; j[1,p]=(u2@nn)/STEP[p]
        for a in range(6):
            for b in range(6): S00+=j[0,a]*cov[a,b]*j[0,b];S01+=j[0,a]*cov[a,b]*j[1,b];S11+=j[1,a]*cov[a,b]*j[1,b]
        S00+=2*SIG**2;S11+=2*SIG**2; det=S00*S11-S01**2
        if np.pi*9*np.sqrt(max(det,0.))*AS**2>maxarea or S00>0.03**2 or S11>0.03**2: continue
        lat=np.degrees(np.arcsin(u[2])); w=np.degrees(3*np.sqrt(S11))+0.02
        x0=cs[c]+np.searchsorted(B[cs[c]:ce[c]],lat-w);x1=cs[c]+np.searchsorted(B[cs[c]:ce[c]],lat+w)
        for i in range(x0,x1):
            if abs((U[i]-u)@e)>4*np.sqrt(S00)+4e-4 or abs(g[i]-gm0)>45: continue
            direc(T,t0,jd[i],R[i],u2); de=(U[i]-u2)@e; dn=(U[i]-u2)@nn
            if (S11*de*de-2*S01*de*dn+S00*dn*dn)/det<9. and m<len(opt): opt[m]=i;m+=1
    return m
@nb.njit(cache=True)
def full(s,k,idx,n,U,R,jd,g,Bl,cs,ce,ct,pos,gm,tp0,cov,maxarea,area2,gapmax,depth):
    st=np.zeros(2); n=grow(s,k,idx,n,U,R,jd,g,Bl,cs,ce,ct,pos,gm,tp0,cov,maxarea,None,gapmax,st); opt=np.empty(16,np.int64)
    for z in range(depth):
        m=options(s,k,idx,n,U,R,jd,g,Bl,cs,ce,ct,pos,gm,tp0,cov,area2,gapmax,opt); bn=n; bs=s.copy();bi=idx.copy();bc=cov.copy()
        for a in range(m):
            s1=s.copy();i1=idx.copy();c1=cov.copy();i1[n]=opt[a]
            x=fit(s1,k,i1,n+1,U,R,jd,pos,gm,tp0,3,c1)
            if not x<7.*(2*n-3): continue
            n1=grow(s1,k,i1,n+1,U,R,jd,g,Bl,cs,ce,ct,pos,gm,tp0,c1,maxarea,None,gapmax,st)
            if n1>bn: bn=n1;bs=s1;bi=i1;bc=c1
        if bn==n or (bn==n+1 and z>0): break      # a lone extra detection is only trusted as the first step
        s[:]=bs;idx[:]=bi;cov[:]=bc;n=bn
    return n
@nb.njit(parallel=True,cache=True)
def run(A,Bk,I,J,U,R,jd,g,Bl,cs,ce,ct,pos,gm,tp0,maxarea,area2,gapmax,depth):
    N=len(A); IDX=-np.ones((N,120),np.int32); nn=np.zeros(N,np.int32); chi=np.full(N,1e30); S=np.zeros((N,6)); KK=np.zeros(N,np.int32); chi4=np.full(N,1e30)
    for q in nb.prange(N):
        idx=np.empty(120,np.int64); idx[0]=I[A[q]];idx[1]=J[A[q]];idx[2]=I[Bk[q]];idx[3]=J[Bk[q]]
        s=np.empty(6)
        if solve2(idx[0],idx[1],idx[2],idx[3],U,R,jd,s)>1e20: continue
        tm=0.25*(jd[idx[0]]+jd[idx[1]]+jd[idx[2]]+jd[idx[3]]); k=int(round((tm-tp0)/2)); cov=np.zeros((6,6))
        for z in range(3): s[z]+=s[3+z]*(tp0+2.*k-tm)
        c=fit(s,k,idx,4,U,R,jd,pos,gm,tp0,4,cov); chi4[q]=c
        r=np.sqrt(s[0]**2+s[1]**2+s[2]**2)
        if not c<16. or r<5.2 or r>31. or (s[3]**2+s[4]**2+s[5]**2)>3.*MU/r: continue
        n=full(s,k,idx,4,U,R,jd,g,Bl,cs,ce,ct,pos,gm,tp0,cov,maxarea,area2,gapmax,depth)
        chi[q]=fit(s,k,idx,n,U,R,jd,pos,gm,tp0,2,cov); nn[q]=n; S[q]=s; KK[q]=k
        for a in range(n): IDX[q,a]=idx[a]
    return IDX,nn,chi,S,KK,chi4
def nvis(jd,ix):
    t=np.sort(jd[ix]); return 1+int((np.diff(t)>3).sum())
def link(d,ti,tj,pl,rev=False,Tmin=4.,Tmax=250.,cmax=14.,dg=40,maxarea=2500.,area2=150000.,gapmax=250.,depth=5,verbose=True,limit=None):
    t0=time.time(); U0,R0=frame(d,rev); jd0=d['jd']; b=np.degrees(np.arcsin(U0[:,2])); cs,ce=crossings(jd0)
    o=np.concatenate([s+np.argsort(b[s:e]) for s,e in zip(cs,ce)]); inv=np.empty(len(o),np.int64); inv[o]=np.arange(len(o))
    U=np.ascontiguousarray(U0[o]);R=np.ascontiguousarray(R0[o]);jd=jd0[o];g=d['g'][o].astype(np.float64);Bl=b[o]; ct=np.array([np.median(jd[s:e]) for s,e in zip(cs,ce)])
    I=inv[ti];J=inv[tj]; tt=0.5*(jd[I]+jd[J]); w=np.argsort(tt); I,J,tt=I[w],J[w],tt[w]
    sgn=-1. if rev else 1.; pos=np.ascontiguousarray(pl['pos']); gm=pl['gm']; tp0=float(pl['t0'])
    cap=400; cnt,K,tested=seeds(I,J,tt,U,R,jd,g,Tmin,Tmax,cmax,dg,cap,0)
    if verbose: print('tracklets',len(I),'pairs tested',tested.sum(),'seeds',cnt.sum(),'cap hit',(cnt>cap).sum(),round(time.time()-t0),'s',flush=True)
    c=np.minimum(cnt,cap); A=np.repeat(np.arange(len(I)),c); Bk=np.concatenate([K[a,:m] for a,m in enumerate(c) if m] or [np.zeros(0,int)]).astype(np.int64)
    if limit: A,Bk=A[:limit],Bk[:limit]
    res=[];CH=20000
    for x in range(0,len(A),CH):
        r=run(A[x:x+CH],Bk[x:x+CH],I,J,U,R,jd,g,Bl,cs,ce,ct,pos,gm,tp0,maxarea,area2,gapmax,depth); keep=r[1]>=6; res.append([z[keep] for z in r])
        if verbose and (x//CH)%10==0: print(' grown',x+CH,'of',len(A),'kept',sum(len(z[1]) for z in res),round(time.time()-t0),'s',flush=True)
    IDX,n,chi,S,KK,c4=[np.concatenate([z[q] for z in res]) for q in range(6)] if res else [np.zeros((0,120),int)]+[np.zeros(0)]*5
    vis=np.array([nvis(jd,IDX[a,:int(n[a])]) for a in range(len(n))],int)
    # greedy, best first, each detection used once
    order=np.lexsort((chi/np.maximum(2*n-6,1),-n,-vis)); used=np.zeros(len(jd),bool); final=[]
    for a in order:
        ix=IDX[a,:int(n[a])]
        if used[ix].sum()>0.34*len(ix): continue
        used[ix]=True; r=np.linalg.norm(S[a,:3]); en=(S[a,3:]**2).sum()/2-MU/r; final.append((int(n[a]),int(vis[a]),chi[a]/(2*n[a]-6),r,-MU/2/en,jd[ix].min(),np.ptp(jd[ix]),np.sort(o[ix]),S[a],int(KK[a])))
    return final
if __name__=='__main__':
    t=time.time(); d=dict(np.load(sys.argv[1])); q=np.load(sys.argv[2]); pl=np.load(sys.argv[3]); rev=len(sys.argv)>5 and sys.argv[5]=='1'
    F=link(d,q['i'],q['j'],pl,rev); import pickle; pickle.dump(F,open(sys.argv[4],'wb'))
    print('links by visits',np.bincount([f[1] for f in F]) if F else 0,round(time.time()-t),'s')
    for f in F[:25]: print(f"n {f[0]} visits {f[1]} chi2/dof {f[2]:.2f} r {f[3]:.2f} a {f[4]:.1f} arc {f[6]:.0f} d")
