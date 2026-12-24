from fit1 import *; from maps import *; import sys
f=pickle.load(open(D9+'g2.pkl','rb')); f['g']=c.M(9,tr(313.4)); mj=58640.9645; k='c4d_190606_230807'
(ra,de,V,w),=pred(f,[mj]); print('PLACE',k,'g RA %.5f Dec %.5f 1 sigma %.1f x %.1f'%(ra,de,w[1],w[0]),flush=True)
q0=A.decam_sec(k); L={}
for da,dd in ((0,0),(.01,0),(-.01,0),(0,.004),(0,-.004),(.02,-.006),(-.02,.006),(.02,.006),(-.02,-.006)):
    try: L.update({v[1]:v for i,v in pix.lst(ra+da,de+dd).items() if A.decam_sec(i)[0]==q0[0] and abs(A.decam_sec(i)[1]-q0[1])<4})
    except Exception as e: pass
print('CCDs',L,flush=True)
if len(sys.argv)>1:
    iv=np.linalg.inv(V); cd=np.cos(np.radians(de))
    for v in L.values():
        r=smap(v,ra,de,'190606',k)
        if r is None: continue
        z=r[0]; Z=np.nan_to_num(z); ch=iv[0,0]*E*E+2*iv[0,1]*E*N+iv[1,1]*N*N; ins=ch<5.99; pk=ins&(Z==maximum_filter(Z,7))&(Z>4.5); print(v[1],'usable %.2f'%np.isfinite(z[ins]).mean(),sorted([(round(float(Z[a,b]),1),round(ra+E[a,b]/3600/cd,5),round(de+N[a,b]/3600,5),'E %.0f N %.0f chi2 %.1f'%(E[a,b],N[a,b],ch[a,b])) for a,b in zip(*np.where(pk))],reverse=True)[:12],flush=True)
