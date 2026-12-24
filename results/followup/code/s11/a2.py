import ap; ap.MK=(1.,1.25)
from mf import *
import re
W=2.5; h,S=pickle.load(open(SC/'orbit_h.pkl','rb'))
RA0,DE0=218.24367,-29.08665; c0=np.cos(np.radians(DE0)); R=[r for r in json.load(open(SC/'dec_all.json')) if '180523' in r['ref']]; t=np.array([r['mjd'] for r in R]); t0=t.mean(); vo=np.array([-11.17,2.99])
cat(RA0,DE0)
page=known.get('https://www.legacysurvey.org/viewer/exposures/',dict(ra=f'{RA0:.5f}',dec=f'{DE0:.5f}',layer='ls-dr10'),tries=5).text; L={}
for ch,b,e,ref in re.findall(r'/viewer/ccd/ls-dr10/([\w-]+)\.xhtml.*?>decam (\w) .*?, ([\d.]+) sec.*?(c4d_\d{6}_\d{6})',page,re.S):
    if '180523' not in ref and b in 'grz' and float(e)>=40: L[ref]=(ch,b,float(e))
print('reference frames without May data',len(L),{b:sum(v[1]==b for v in L.values()) for b in 'grz'},flush=True)
def one(ims,b):
    F=Frame(ims,RA0,DE0,b); A=amp(F,W,10**(-.4*(EXP[b]-22.5))); q=(np.abs(F.X)<110)&(np.abs(F.Y)<110)&np.isfinite(A); md=np.median(A[q]); return A-md,1.48*np.median(np.abs(A[q]-md)),F
ref={b:[] for b in 'grz'}
for r,(ch,b,e) in sorted(L.items()):
    if len(ref[b])>=6: continue
    try: A,s,F=one([f.ccd_image(ch,'ls-dr10',SC/'ccd')],b)
    except Exception as ex: print('  ',r,b,'not used:',str(ex)[:50]); continue
    ref[b].append((r,A,s)); (SC/'ccd'/f'{ch}.fits').unlink(missing_ok=True)
g=ap.np.arange(-HALF,HALF+PX/2,PX); j0=i0=len(g)//2
REF={}
for b,v in ref.items():
    n=sum(np.nan_to_num(A)/s**2 for _,A,s in v); w=sum(np.isfinite(A)/s**2 for _,A,s in v); REF[b]=np.where(w>0,n/np.maximum(w,1e-9),np.nan); print('reference',b,[x[0] for x in v],'at the place',round(float(REF[b][j0,i0]),3),'+-',round(1/np.sqrt(w[j0,i0]),3),flush=True)
MM=[];pos=[]
for r in R:
    A,s,F=one(decam(r['ref'],RA0,DE0),r['band']); MM.append((A,s)); w=int(3.2/PX); d=(r['mjd']-t0)*24; cx,cy=vo*d; i,j=int(round((cx+HALF)/PX)),int(round((cy+HALF)/PX)); Z=(A/s)[j-w:j+w+1,i-w:i+w+1]; k=np.unravel_index(np.nanargmax(Z),Z.shape); yy,xx=np.mgrid[-2:3,-2:3]; q=Z[k[0]-2:k[0]+3,k[1]-2:k[1]+3]
    if q.shape!=(5,5): print(r['ref'],'edge'); pos.append(None); continue
    B=np.c_[np.ones(25),xx.ravel()*PX,yy.ravel()*PX,(xx.ravel()*PX)**2,(xx*yy).ravel()*PX**2,(yy.ravel()*PX)**2]; cf=np.linalg.lstsq(B,q.ravel(),rcond=None)[0]; H=np.array([[2*cf[3],cf[4]],[cf[4],2*cf[5]]]); o=np.linalg.solve(H,-cf[1:3]); z=Z[k]; er=np.sqrt(np.diag(np.linalg.inv(-H*z))); x,y=(i-w+k[1])*PX-HALF+o[0],(j-w+k[0])*PX-HALF+o[1]; pos.append((r['ref'],r['band'],r['mjd'],x,y,er[0],er[1],float(z),float(z*s)))
    print(r['ref'],r['band'],round(r['mjd'],5),'RA',round(RA0+x/3600/c0,5),'Dec',round(DE0+y/3600,5),'E N',round(x,2),round(y,2),'+-',er.round(2),'S/N',round(float(z),1),'A',round(float(z*s),2),flush=True)
P=[p for p in pos if p]; T=np.array([(p[2]-t0)*24 for p in P]); X=np.array([p[3:5] for p in P]); Er=np.array([p[5:7] for p in P]); e_=np.hypot(Er,.05); wt=1/e_**2
def chi(v): m=((X-np.outer(T,v))*wt).sum(0)/wt.sum(0); return (((X-np.outer(T,v)-m)/e_)**2).sum(),m
v=[]; 
for k in (0,1): A_=np.c_[np.ones(len(T)),T]/e_[:,k:k+1]; C_=np.linalg.inv(A_.T@A_); s_=C_@A_.T@(X[:,k]/e_[:,k]); v.append((s_[1],np.sqrt(C_[1,1])))
print('fitted motion arcsec/h',np.round(v,2).tolist(),'| orbit',vo.tolist()); print('chi2 of 18 numbers: orbit motion',round(chi(vo)[0],1),'(16 free) fixed',round(chi(np.zeros(2))[0],1),'reversed',round(chi(-vo)[0],1),'best line',round(chi(np.array([v[0][0],v[1][0]]))[0],1)); m=chi(vo)[1]; me=1/np.sqrt(wt.sum(0)); print('mean place',RA0+m[0]/3600/c0,DE0+m[1]/3600,'+-',me.round(3),'arcsec at MJD',t0)
json.dump(dict(frames=[dict(zip(('image','band','mjd_mid','E','N','eE','eN','sn','A'),map(lambda q:q if isinstance(q,str) else float(q),p))) for p in P],ra0=RA0,dec0=DE0,mean=[RA0+m[0]/3600/c0,DE0+m[1]/3600],mean_err=me.tolist(),mjd=t0),open(SC/'may.json','w'))
# with the reference taken off
rng=np.random.default_rng(8)
def st(ox,oy,sub,v=vo,rad=1.2):
    b_=-9
    for a in np.arange(-rad,rad+.1,.4):
        for b in np.arange(-rad,rad+.1,.4):
            n=d=0
            for (A,s),r in zip(MM,R):
                tt=(r['mjd']-t0)*24; j=int(round((oy+b+v[1]*tt+HALF)/PX)); i=int(round((ox+a+v[0]*tt+HALF)/PX)); q=A[j,i]-(REF[r['band']][j,i] if sub else 0)
                if np.isfinite(q): n+=q/s**2; d+=1/s**2
            if d>0 and n/np.sqrt(d)>b_: b_=n/np.sqrt(d); A_=n/d
    return b_
for sub in (0,1):
    on=st(0,0,sub); c=np.array([st(a*np.cos(b),a*np.sin(b),sub) for a,b in zip(rng.uniform(15,85,500),rng.uniform(0,2*np.pi,500))]); c=c[c>-8]; print('reference taken off' if sub else 'plain','S/N',round(on,1),'controls median',np.median(c).round(1),'99%',np.percentile(c,99).round(1),'max',c.max().round(1),'as high',int((c>=on).sum()),'of',len(c))
