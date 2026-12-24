"""Session B's growth step on session A's seeds and index, for the whole sky. For each seed the rows within a tube around the
predicted path are copied out, then `full` of my link.py runs on them (branches in long ellipses). Output: A's track files,
so extend.py follows unchanged.
usage: GAIA_WORK=DIR growb.py ADIR(code of A) DIR SEEDDIR OUT TA TB [WORKERS] [PHASE] [IDX]"""
import sys,os
os.environ['NUMBA_CACHE_DIR']=os.path.join(os.path.dirname(os.path.abspath(__file__)),'__pycache__','growb')   # keep apart from A's cache
import glob,time,importlib.util,numpy as np,numba as nb,concurrent.futures as cf,multiprocessing as mp
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)   # own numba cache: see top
import link as B
from tracklets import EPS,MU
ADIR=os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else os.environ['ADIR']
os.environ['ADIR']=ADIR; sys.path.append(ADIR)
import geom as M
_s=importlib.util.spec_from_file_location('alink',ADIR+'/link.py');AL=importlib.util.module_from_spec(_s);sys.modules['alink']=AL;_s.loader.exec_module(AL)
from cells import NXC,OFC,N1,O1,cellof
row,interpG=AL.row,AL.interpG; WIN=250.; AS=B.AS
_p=np.load(M.W+'/planets.npy');CE,SE=np.cos(EPS),np.sin(EPS)
def ecl(v): return np.stack([v[...,0],v[...,1]*CE+v[...,2]*SE,-v[...,1]*SE+v[...,2]*CE],-1)
POS=np.ascontiguousarray(ecl(_p[:,:,1:4].transpose(1,0,2)));TP0=_p[0,0,0]-M.T0
GMP=2.9591220828559e-4*np.array([1+5.977e-6,1/1047.3486,1/3497.898,1/22902.98,1/19412.24])
@nb.njit(cache=True)
def rot(u,CE,SE):
    y=u[1]*CE+u[2]*SE;u[2]=-u[1]*SE+u[2]*CE;u[1]=y
@nb.njit(cache=True)
def grab(s,k,cov,ta,tb,X,Y,n0,rt,gt0,gdt,gG,NXC,OFC,N1,O1,pos,gm,tp0,CE,SE,rows,maxr,gbar):
    """row numbers near the predicted path between ta and tb"""
    r2d=180/np.pi;tk=tp0+2.*k;nb_=max(1,int(np.ceil((tk-ta)/4))+1);nf=max(1,int(np.ceil((tb-tk)/4))+1);t0=tk-4.*nb_
    T=B.table(s,k,nb_,nf,pos,gm);TT=np.empty((6,len(T),6))
    for p in range(6):
        q=s.copy();q[p]+=B.STEP[p];TT[p]=B.table(q,k,nb_,nf,pos,gm)
    m=0;G=np.empty(3);u=np.empty(3);v=np.empty(3);e=np.empty(3);n=np.empty(3);j=np.empty((2,6));w=np.empty(3);nr=len(rt)-1;two=len(Y[0])>0
    for b in range(max(0,np.searchsorted(rt,ta)-1),min(nr,np.searchsorted(rt,tb))):
        if X[4][b+1]==X[4][b] and (not two or Y[4][b+1]==Y[4][b]): continue
        tc=.5*(rt[b]+rt[b+1]);interpG(tc,gt0,gdt,gG,G);rot(G,CE,SE);B.direc(T,t0,tc,G,u);B.basis(u,e,n);S0=0.;S1=0.;S2=0.
        for p in range(6):
            B.direc(TT[p],t0,tc,G,v);j[0,p]=(v@e)/B.STEP[p];j[1,p]=(v@n)/B.STEP[p]
        for a in range(6):
            for c in range(6): S0+=j[0,a]*cov[a,c]*j[0,c];S1+=j[0,a]*cov[a,c]*j[1,c];S2+=j[1,a]*cov[a,c]*j[1,c]
        h=.5*(S0+S2);z=np.sqrt(max(0.,.25*(S0-S2)**2+S1**2));mj=np.sqrt(h+z);area=np.pi*9*np.sqrt(max(S0*S2-S1*S1,0.))*AS**2
        if area>4e6: continue
        rad=min(.9,3*mj*r2d+.07);ang=.5*np.arctan2(2*S1,S0-S2);ok=False
        lo1=1e9;hi1=-1e9;lo2=1e9;hi2=-1e9;ra0=0.
        for f in (0.,-1.,1.):
            d=f*min(rad,2*mj*r2d)/r2d
            for a in range(3): w[a]=u[a]+d*(np.cos(ang)*e[a]+np.sin(ang)*n[a])
            y=w[1]*CE-w[2]*SE;zz=w[1]*SE+w[2]*CE;rr=np.sqrt(w[0]**2+y*y+zz*zz);dc=np.arcsin(zz/rr)*r2d;rc=(np.arctan2(y,w[0])*r2d)%360
            if f==0.: ra0=rc;dc0=dc
            q=min(179,int(dc+90));c1=O1[q]+min(N1[q]-1,int(rc*N1[q]/360))
            if (X[5][b,c1>>3]>>(c1&7))&1: ok=True
        if not ok: continue
        # rows of the cells inside the tube
        for jd in range(max(0,int((dc0-rad+90)*4)),min(719,int((dc0+rad+90)*4))+1):
            cd=max(.01,np.cos(min(89.5,abs(jd*.25-89.875))/r2d));dx=min(179.9,rad/cd);c0=int(np.floor((ra0-dx)*NXC[jd]/360));c2=int(np.floor((ra0+dx)*NXC[jd]/360))
            if c2-c0>=NXC[jd]: c2=c0+NXC[jd]-1
            for cc in range(c0,c2+1):
                ce=OFC[jd]+cc%NXC[jd]
                for ds in range(2 if two else 1):
                    Z=X if ds==0 else Y;hi=Z[4][b+1]
                    if Z[4][b]==hi: continue
                    r=AL.findcell(Z,Z[4][b],hi,ce,NXC,OFC)
                    while r<hi and cellof(Z[1][r],Z[2][r],NXC,OFC)==ce:
                        if abs(Z[3][r]-gbar)<50:
                            tt,g=row(X,Y,n0,r if ds==0 else r+n0,rt,w);rot(w,CE,SE);x=((w-u)@e)*r2d;y=((w-u)@n)*r2d;l=x*np.cos(ang)+y*np.sin(ang);t=-x*np.sin(ang)+y*np.cos(ang)
                            if abs(l)<rad and abs(t)<min(rad,3*np.sqrt(max(h-z,0.))*r2d+.07) and m<maxr: rows[m]=r if ds==0 else r+n0;m+=1
                        r+=1
    return m
@nb.njit(cache=True)
def nv(jd,idx,n):
    t=np.sort(jd[idx[:n]]);c=1
    for a in range(1,n): c+=t[a]-t[a-1]>.6
    return c
@nb.njit(cache=True)
def one(R4,X,Y,n0,rt,gt0,gdt,gG,NXC,OFC,N1,O1,pos,gm,tp0,CE,SE,out,st,area2,depth):
    """returns number of members; rows in out; st: chi2, state(6), table index"""
    r4=np.unique(R4)
    if len(r4)<4 or r4[0]<0: return 0
    MX=60000;rows=np.empty(MX,np.int64);U=np.empty((4,3));R=np.empty((4,3));jd=np.empty(4);g=np.empty(4)
    for a in range(4): jd[a],x=row(X,Y,n0,r4[a],rt,U[a]);rot(U[a],CE,SE);interpG(jd[a],gt0,gdt,gG,R[a]);rot(R[a],CE,SE);g[a]=(21-x)*64
    o=np.argsort(jd);s=np.empty(6);idx=np.empty(120,np.int64);idx[:4]=o;r4=r4.copy()
    if B.solve2(o[0],o[1],o[2],o[3],U,R,jd,s)>1e20: return 0
    tm=jd.mean();k=int(round((tm-tp0)/2));cov=np.zeros((6,6))
    for z in range(3): s[z]+=s[3+z]*(tp0+2.*k-tm)
    c=B.fit(s,k,idx,4,U,R,jd,pos,gm,tp0,4,cov);r=np.sqrt(s[0]**2+s[1]**2+s[2]**2)
    if not c<20. or r<4.9 or r>34. or (s[3]**2+s[4]**2+s[5]**2)>3.*MU/r: return 0
    gb=g.mean();m=grab(s,k,cov,jd.min()-WIN,jd.max()+WIN,X,Y,n0,rt,gt0,gdt,gG,NXC,OFC,N1,O1,pos,gm,tp0,CE,SE,rows,MX-4,gb)
    # local table: seed rows first in the list of candidates, no doubles
    for a in range(4):
        have=False
        for q in range(m):
            if rows[q]==r4[a]: have=True;break
        if not have: rows[m]=r4[a];m+=1
    u=np.empty(3);Ul=np.empty((m,3));Rl=np.empty((m,3));tl=np.empty(m);gl=np.empty(m);w=np.empty(3)
    for q in range(m): tl[q],x=row(X,Y,n0,rows[q],rt,u);rot(u,CE,SE);Ul[q]=u;interpG(tl[q],gt0,gdt,gG,w);rot(w,CE,SE);Rl[q]=w;gl[q]=(21-x)*64
    o=np.argsort(tl);cs=[0]
    for q in range(1,m):
        if tl[o[q]]-tl[o[q-1]]>1200/86400.: cs.append(q)
    cs=np.array(cs);ce=np.empty(len(cs),np.int64);ce[:-1]=cs[1:];ce[-1]=m;ct=np.empty(len(cs))
    for c in range(len(cs)):
        q=o[cs[c]:ce[c]].copy();ct[c]=np.median(tl[q]);o[cs[c]:ce[c]]=q[np.argsort(Ul[q,2])]
    Ul=Ul[o];Rl=Rl[o];tl=tl[o];gl=gl[o];rl=rows[:m][o];Bl=np.degrees(np.arcsin(Ul[:,2]))
    for a in range(4): 
        for q in range(m):
            if rl[q]==r4[a]: idx[a]=q
    n=B.full(s,k,idx,4,Ul,Rl,tl,gl,Bl,cs,ce,ct,pos,gm,tp0,cov,2500.,area2,WIN,depth);st[0]=B.fit(s,k,idx,n,Ul,Rl,tl,pos,gm,tp0,2,cov);st[1:7]=s;st[7]=k;st[8]=nv(tl,idx,n);st[9]=m
    # state at the member nearest the middle, as seen (light time)
    ia=0
    for a in range(n):
        out[a]=rl[idx[a]]
        if abs(tl[idx[a]]-tp0-2.*k)<abs(tl[idx[ia]]-tp0-2.*k): ia=a
    st[10]=tl[idx[ia]];st[11]=out[ia];sg=1 if st[10]>tp0+2.*k else -1;T=B.table(s,k,40 if sg<0 else 1,40 if sg>0 else 1,pos,gm);t0=tp0+2.*k-4.*(40 if sg<0 else 1);d=B.direc(T,t0,st[10],Rl[idx[ia]],u)
    tt=st[10]-d/B.C;B.where(T,0,t0,0,tt-.5,u);B.where(T,0,t0,0,tt+.5,w);v=w-u;B.where(T,0,t0,0,tt,u)
    st[12:15]=u-Rl[idx[ia]];st[15:18]=v
    return n
def dec1(v): return np.array([v[0],v[1]*CE-v[2]*SE,v[1]*SE+v[2]*CE])
def job(a):
    f,D,OUT,phase,idx,area2,depth=a;name=os.path.basename(f)[6:-4];fo=f'{OUT}/tracks_{name}.npz'
    if os.path.exists(fo): return None
    t=time.time();d=AL.Det(D,phase,idx);z=np.load(f);n=len(z['a1'])
    if n==0: return None
    uq,inv=np.unique(np.concatenate([z[k] for k in('a1','b1','a2','b2')]),return_inverse=True);R=d.rows(uq)[inv].reshape(4,n).T.copy();gG=np.ascontiguousarray(d.gG);O={k:[] for k in('n','v','chi','s','p','t0','m','c4')};st=np.zeros(18);out=np.empty(130,np.int64);fitted=0;u=np.empty(3);nvis=np.zeros(10,int);mm=0
    for i in range(n):
        k=one(R[i],d.X[0],d.X[1],d.n0,d.rt,d.gt[0],d.gt[1]-d.gt[0],gG,NXC,OFC,N1,O1,POS,GMP,TP0,CE,SE,out,st,area2,depth)
        if k==0: continue
        fitted+=1;v=int(st[8]);nvis[min(v,9)]+=1;mm=max(mm,st[9])
        if v<4 or not st[0]<3.5*(2*k-6): continue
        row(d.X[0],d.X[1],d.n0,int(st[11]),d.rt,u);A=M.frame(u);x=dec1(st[12:15]);w=dec1(st[15:18]);q=A[2]@x;O['n'].append(k);O['v'].append(v);O['chi'].append(st[0]);O['s'].append(0.);O['p'].append([A[0]@x/q,A[1]@x/q,1/q,A[0]@w/q,A[1]@w/q,A[2]@w/q]);O['t0'].append(st[10]);o=np.full(60,-1,np.int64);o[:min(k,60)]=out[:min(k,60)];O['m'].append(o);O['c4'].append(0.)
    kn=len(O['n']);O={k:np.array(v) for k,v in O.items()};keep=[];used=set()
    if kn:
        for i in np.lexsort((O['chi'],-O['n'],-O['v'])):
            m=[int(x) for x in O['m'][i] if x>=0]
            if sum(x in used for x in m)>=.5*len(m): continue
            keep.append(i);used.update(m)
    else: O['m']=np.zeros((0,60),int);O['p']=np.zeros((0,6))
    keep=np.array(keep,np.int64);O={k:v[keep] for k,v in O.items()};O['tid']=np.where(O['m']>=0,d.tid(np.maximum(O['m'],0)),0);np.savez(fo+'.tmp.npz',tref=float(name),stat=nvis,**{k:v for k,v in O.items() if k!='m'});os.replace(fo+'.tmp.npz',fo)
    return dict(tref=name,seeds=n,fitted=fitted,visits=nvis.tolist(),grown=kn,kept=len(keep),rows=int(mm),t=round(time.time()-t,1))
def main():
    D,Sd,OUT=sys.argv[2:5];ta,tb=float(sys.argv[5]),float(sys.argv[6]);w=int(sys.argv[7]) if len(sys.argv)>7 else 3;phase=float(sys.argv[8]) if len(sys.argv)>8 else 0.;idx=sys.argv[9] if len(sys.argv)>9 else 'idx'
    os.makedirs(OUT,exist_ok=True);J=[(f,D,OUT,phase,idx,float(os.environ.get('AREA2',150000)),int(os.environ.get('DEPTH',5))) for f in sorted(glob.glob(Sd+'/seeds_?????.npz')) if ta<=float(f[-9:-4])<=tb]
    with cf.ProcessPoolExecutor(w,mp_context=mp.get_context('spawn')) as e:
        for r in e.map(job,J): print(r,flush=True)
if __name__=='__main__': main()
