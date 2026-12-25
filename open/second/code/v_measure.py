"""Object V: fine fit of place and motion on local cut-outs, copies planted before the fixed light is taken away.
usage: v_measure.py DIR west north rate_west rate_north [out.json]"""
import sys,json,csv,numpy as np; from scipy.ndimage import spline_filter,map_coordinates,binary_dilation; from scipy.optimize import minimize; import sep
D=sys.argv[1]; x0=np.array([float(v) for v in sys.argv[2:6]]); z=np.load(D+"/prep.npz"); I,V,t,med,gw,gn,G,info=[z[k] for k in("I","V","t","med","gw","gn","G","info")]; N=I.shape[1]; H=N//2; T0=float(t.mean()); hr=(t-T0)*24; rng=np.random.default_rng(11)
psf=np.load(D+"/psf.npy"); co=spline_filter(np.pad(psf,4),order=3); R=45; yy,xx=np.mgrid[-R:R+1,-R:R+1]
dm=med-sep.Background(med.copy(order="C"),bw=60,bh=60).back(); MASK=binary_dilation(dm>12,iterations=1)|binary_dilation(dm>150,iterations=3)
def P(dx,dy,w=1.): return map_coordinates(co,[(yy-dy)/w+19,(xx-dx)/w+19],order=3,prefilter=False,mode="constant")/w**2
SEP=[abs(t-t[i])*1440>=28 for i in range(len(t))]
class Loc:
    def __init__(s,cx,cy,plant=None):       # cx, cy: whole pixels from the centre
        s.cx,s.cy=cx,cy; sl=(slice(cy+H-R,cy+H+R+1),slice(cx+H-R,cx+H+R+1)); s.sl=sl; A=I[(slice(None),)+sl].astype(float); s.m=~MASK[sl]
        if plant:
            f,p,w=plant; A=A+np.array([f*P(p[0]-cx+p[2]*h,p[1]-cy+p[3]*h,w) for h in hr])
        v=V[(slice(None),)+sl].astype(float); d=[]
        for i in range(len(t)):
            B=A[SEP[i]]; q=1/v[SEP[i]]; md=np.median(B,0); q=np.where(abs(B-md)>4*np.sqrt(v[SEP[i]]),0,q); r=(B*q).sum(0)/np.maximum(q.sum(0),1e-20); e=A[i]-r; d.append(e-np.median(e[s.m]))
        s.D=np.array(d); s.W=np.where(s.m,1/v,0)
    def ab(s,p,w=1.):
        a=[];b=[]
        for i,h in enumerate(hr):
            q=P(p[0]-s.cx+p[2]*h,p[1]-s.cy+p[3]*h,w); a.append((s.D[i]*s.W[i]*q).sum()); b.append((s.W[i]*q*q).sum())
        return np.array(a),np.array(b)
    def score(s,p,w=1.): a,b=s.ab(p,w); return a.sum()/np.sqrt(b.sum())
    def fit(s,p):
        r=minimize(lambda q:-s.score(q),p,method="Nelder-Mead",options=dict(initial_simplex=np.array(p)+np.vstack([np.zeros(4),np.diag([.8,.8,1.2,1.2])]),xatol=.02,fatol=.005,maxfev=160)); return r.x,-r.fun
    def width(s,p):
        W=np.arange(.5,2.01,.125); c=[s.score(p,w) for w in W]; k=int(np.argmax(c)); 
        return float(W[k] if k in(0,len(W)-1) else W[k]+.0625*(c[k-1]-c[k+1])/(c[k-1]-2*c[k]+c[k+1]))
if __name__=="__main__":
    L=Loc(int(round(x0[0])),int(round(x0[1]))); p,s=L.fit(x0); a,b=L.ab(p); F=a.sum()/b.sum(); print("fit",np.round(p,2),"raw score %.2f"%s,"flux %.1f"%F,flush=True)
    # empty places, same motion: scatter of the forced score
    E=[];PL=[]
    while len(E)<200:
        cx,cy=rng.integers(-300,301,2)
        if np.hypot(cx-p[0],cy-p[1])<25: continue
        j,i=cy+H,cx+H
        if MASK[j-12:j+13,i-12:i+13].mean()>.03 or not (V[:,j-R:j+R+1,i-R:i+R+1]<1e10).all(): continue
        E.append((int(cx),int(cy)))
    Q=[Loc(*e) for e in E]; fs=np.array([[q.ab([e[0]+u,e[1]+v,p[2],p[3]]) for u,v in((0,0),(8,0),(0,8),(-8,-8))] for q,e in zip(Q,E)]); sc=(fs[:,:,0].sum(-1)/np.sqrt(fs[:,:,1].sum(-1))).ravel(); sg=1.4826*np.median(abs(sc-np.median(sc))); print("empty places",len(sc),"scatter of score %.2f mean %.2f max %.2f"%(sg,sc.mean(),sc.max()/sg),flush=True)
    part=lambda sel,a,b:(a[sel].sum()/np.sqrt(b[sel].sum())/sg,a[sel].sum()/b[sel].sum(),1/np.sqrt(b[sel].sum())*sg); n=np.arange(48); parts={}
    for k,m in dict(all=n>=0,half1=n<24,half2=n>=24,q1=n<12,q2=(n>=12)&(n<24),q3=(n>=24)&(n<36),q4=n>=36,odd=n%2==0,even=n%2==1).items(): parts[k]=[round(float(v),2) for v in part(m,a,b)]
    print(parts,flush=True)
    pl=[]
    for e in E[:100]:
        q=np.array([e[0]+rng.uniform(-.5,.5),e[1]+rng.uniform(-.5,.5),p[2],p[3]]); K=Loc(e[0],e[1],(F,q,1.)); r,s1=K.fit(q+rng.normal(size=4)*[.4,.4,.5,.5]); a1,b1=K.ab(r); pl.append([*(r-q),a1.sum()/b1.sum()/F,s1/sg,K.width(r)])
    pl=np.array(pl); g=np.hypot(pl[:,0],pl[:,1])<3; rb=lambda v:float(1.4826*np.median(abs(v-np.median(v)))); er=[rb(pl[g,k]) for k in range(4)]; gain=float(np.median(pl[g,4])); 
    wd=L.width(p); tie=float(np.median(info[:,2])); zpe=.03
    d0=np.radians(31.55); w,no=p[0],p[1]; X,Y=-w/206264.806,no/206264.806; den=np.cos(d0)-Y*np.sin(d0); ra=127.64+np.degrees(np.arctan2(X,den)); de=np.degrees(np.arctan((np.sin(d0)+Y*np.cos(d0))/np.hypot(X,den)))
    f=F/gain; mag=27-2.5*np.log10(f); res=dict(object="V",T_mid_mjd_utc=round(T0,6),ra=round(float(ra),6),dec=round(float(de),6),err_as=[round(float(np.hypot(er[0],.05)),2),round(float(np.hypot(er[1],.05)),2)],rate_west=round(float(p[2]),2),rate_north=round(float(p[3]),2),rate_err=[round(er[2],2),round(er[3],2)],sn=round(float(s/sg),2),noise_scale=round(float(sg),3),empty_n=len(sc),empty_max_sn=round(float(sc.max()/sg),2),G=round(float(mag),2),G_err=round(float(np.hypot(1.0857*rb(pl[g,4])/gain,zpe)),2),copy_flux_back=round(gain,3),copies_found=float(g.mean()),copies_sn=[round(float(v),1) for v in np.percentile(pl[g,5],[2.5,50,97.5])],width=round(wd,2),width_copies=[round(float(v),2) for v in np.percentile(pl[g,6],[2.5,50,97.5])],parts_sn_flux_err=parts,xy=[float(v) for v in p])
    print(json.dumps(res,indent=0)); 
    if len(sys.argv)>6: json.dump(res,open(sys.argv[6],"w"),indent=1)
