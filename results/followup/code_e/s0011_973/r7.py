"""Rule 7: reference-subtracted, wide-filter maps about the predicted place; one orbit through several nights."""
from pr5 import *; import det2; from scipy.ndimage import gaussian_filter,map_coordinates
STP=.35; TS=(1.2,2.5,4.); HX,HY=190.,150.
E,N=np.meshgrid(np.arange(-HX,HX,STP),np.arange(-HY,HY,STP)); BAND={'g':'g','r':'r','i':'i','z':'z'}
def samp(v,ra,de,sm=2.4):
    A,w,_=pix.ccd(*v[:2]); sg=pix.seeing(np.array(A,float)); cd=np.cos(np.radians(de)); x,y=map(float,w.all_world2pix(ra,de,0)); r=900; y0,y1,x0,x1=max(0,int(y)-r),min(A.shape[0],int(y)+r),max(0,int(x)-r),min(A.shape[1],int(x)+r)
    if y1-y0<200 or x1-x0<200: return None
    a=np.array(A[y0:y1,x0:x1],float); bad=~np.isfinite(a)|(a<=0); a[bad]=np.median(a[~bad]); a=gaussian_filter(a,np.sqrt(max(.01,sm**2-sg**2))); e1=np.array([w.all_world2pix(ra+dx/3600/cd,de+dy/3600,0) for dx,dy in ((0,0),(100,0),(0,100))]); J_=np.c_[e1[1]-e1[0],e1[2]-e1[0]]/100; X=x-x0+J_[0,0]*E+J_[0,1]*N; Y=y-y0+J_[1,0]*E+J_[1,1]*N; g=map_coordinates(a,[Y,X],order=1,mode='constant',cval=np.nan); b=map_coordinates(bad.astype(float),[Y,X],order=1,mode='constant',cval=1.); g[b>.2]=np.nan; return g-np.nanmedian(g)
nmad=lambda z:1.48*np.nanmedian(abs(z-np.nanmedian(z)))
def diff(v,ra,de,day,nref=2,log=''):
    I=samp(v,ra,de)
    if I is None: return None
    L=pix.lst(ra,de); refs=[]
    for i,u in L.items():
        if u[2]!=v[2] or i[4:10]==day or len(refs)>=nref: continue
        try: q=samp(u,ra,de)
        except Exception: continue
        if q is None or np.isfinite(q).mean()<.5: continue
        b=(q>25*nmad(q))&(q<1500*nmad(q))&(I>25*nmad(I)); 
        if b.sum()<200: continue
        k=np.nanmedian(I[b]/q[b]); 
        if nmad(q)*k<2.5*nmad(I): refs.append((q*k,(nmad(q)*k)**2,i))
    n0=nmad(I); star=I>(9 if refs else 4)*n0
    if refs:
        W=[np.where(np.isfinite(q),1/s,0) for q,s,_ in refs]; ref=sum(np.nan_to_num(q)*w for (q,s,_),w in zip(refs,W))/np.maximum(sum(W),1e-12); g=(sum(W)>0); D=np.where(g,I-ref,np.nan); star|=ref>9*n0
    else: D=I
    m=(gaussian_filter(star.astype(float),1.5)>.12)|~np.isfinite(D); B=200; g=np.array([[np.median(D[a:a+B,b_:b_+B][~m[a:a+B,b_:b_+B]]) if (~m[a:a+B,b_:b_+B]).sum()>4000 else np.nan for b_ in range(0,D.shape[1],B)] for a in range(0,D.shape[0],B)]); g=np.where(np.isfinite(g),g,np.nanmedian(g)); iy,ix=np.indices(D.shape); D=D-map_coordinates(g,[(iy-B/2)/B,(ix-B/2)/B],order=1,mode='nearest'); print('   ',log,v[:3],'references',[r[2] for r in refs],'masked %.2f'%m.mean(),flush=True); s=nmad(D[~m]); return np.where(m,0,D/s),(~m).astype(float)
def filt(D,W,t):
    p=t/STP; v=gaussian_filter(W,p); z=gaussian_filter(D*W,p)/np.sqrt(np.maximum(gaussian_filter(W,p/1.414),1e-3)); z[v<.35]=np.nan; q=np.nanpercentile(z,[16,50,84]); return (z-q[1])/((q[2]-q[0])/2)
def night(f,exps,nd=2000):
    P,_=where(f,[e[1] for e in exps],[l.site]*len(exps),nd); D=W=None
    for e,(ra,de) in zip(exps,P):
        L=pix.lst(ra[0],de[0]); v=L.get(e[0]) or next((u for i,u in L.items() if A_(i,e[0])),None)
        if not v: print('   ',e[0],'no pixels'); continue
        r=diff(v,ra[0],de[0],e[0][4:10],log=e[0]); KEEP.append((e[0],e[2],e[1],r,ra[0],de[0]))
        if r is None: continue
        D=r[0] if D is None else D+r[0]; W=r[1] if W is None else W+r[1]
    w=(W>.5*W.max()); D=np.where(w,D/np.sqrt(np.maximum(W,1)),0); ra,de=P[0]; cd=np.cos(np.radians(de[0])); return [filt(D,w.astype(float),t) for t in TS],(ra-ra[0])*cd*3600,(de-de[0])*3600,ra,de
def look(z,e,n,o): 
    i=np.rint((n+o[1]+HY)/STP).astype(int); j=np.rint((e+o[0]+HX)/STP).astype(int); ok=(i>=0)&(j>=0)&(i<z.shape[0])&(j<z.shape[1]); r=np.full(len(e),np.nan); r[ok]=z[i[ok],j[ok]]; return r
def score(NN,o,full=False):
    b=(-99,)
    for q in range(len(TS)):
        v=np.array([look(n[0][q],n[1],n[2],o) for n in NN]); ok=np.isfinite(v); k=ok.sum(0); s=np.where(k>=max(1,len(NN)-1),np.nansum(v,0)/np.sqrt(np.maximum(k,1)),-9); j=int(s.argmax())
        if s[j]>b[0]: b=(float(s[j]),TS[q],j,v[:,j].round(1).tolist())
    return b
def test(NN,name,lo=20,hi=120,n=300):
    r=score(NN,(0,0)); g=np.random.default_rng(6); ct=[]
    while len(ct)<n:
        d,a=g.uniform(lo,hi),g.uniform(0,2*np.pi); ct.append(score(NN,(d*np.cos(a),d*np.sin(a)))[0])
    ct=np.array(ct); print(name,': best sum/sqrt(n) %.1f, filter %.1f, nights %s; controls median %.1f, 99%% %.1f, max %.1f, p %.3f'%(r[0],r[1],r[3],np.median(ct),np.percentile(ct,99),ct.max(),(1+(ct>=r[0]).sum())/(1+n)),'places',[(round(float(x[3][r[2]]),5),round(float(x[4][r[2]]),5)) for x in NN],flush=True); return r
KEEP=[]
SETS={'f19g':[('c4d_190215_074213',58529.3215,'g')],'f19i':[('c4d_190227_092325',58541.3918,'i')],'f20r':[t for t in T if t[0]=='c4d_200202_082433'],'m18':[t for t in T if t[0].startswith('c4d_180523')]}
if __name__=='__main__':
    f=load(sys.argv[1]); names=sys.argv[2].split(','); NN=[]
    for s in names: NN.append(night(f,SETS[s])); pickle.dump(NN[-1],open(D11+f'r7_{sys.argv[1]}_{s}.pkl','wb')); test([NN[-1]],'  '+s)
    test(NN,'ALL '+'+'.join(names))
