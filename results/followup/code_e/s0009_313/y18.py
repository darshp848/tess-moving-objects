import maps; maps.HX,maps.HY=560.,260.; maps.E,maps.N=np_=__import__('numpy').meshgrid(__import__('numpy').arange(-560,560,.3),__import__('numpy').arange(-260,260,.3))
from fit1 import *; import pix; from maps import maximum_filter; smap=maps.smap
f=pickle.load(open(D9+'g2.pkl','rb')); f['g']=c.M(9,tr(313.4)); X=[('c4d_180312_060456',58189.2539,'r'),('c4d_180312_062843',58189.2704,'r'),('c4d_180312_060258',58189.2526,'g'),('c4d_180312_062645',58189.2691,'g')]; P=pred(f,[x[1] for x in X]); ra0,de0=P[0][0],P[0][1]; E,N=maps.E,maps.N
for x,p in zip(X,P): print('PLACE',x[0],x[2],'RA %.5f Dec %.5f 1 sigma %.0f x %.0f, from the first %.2f E %.2f N'%(p[0],p[1],p[3][1],p[3][0],(p[0]-ra0)*3600*.971,(p[1]-de0)*3600),flush=True)
if len(sys.argv)>1:
    V=P[0][2]; iv=np.linalg.inv(V); ch=iv[0,0]*E*E+2*iv[0,1]*E*N+iv[1,1]*N*N; ins=ch<7; out={}; cd=np.cos(np.radians(de0)); evs=np.linalg.eigh(V); ax=evs[1][:,1]*evs[0][1]**.5
    for x,p in zip(X,P):
        q=A.decam_sec(x[0]); L={}
        for s in (-2,-1,0,1,2):
            for t in (-1,1):
                a,d=p[0]+(s*ax[0]+t*30)/3600/cd,p[1]+(s*ax[1])/3600
                if abs(s*ax[0])>540 or abs(s*ax[1])>250: continue
                try: L.update({v[1]:v for i,v in pix.lst(a,d).items() if A.decam_sec(i)[0]==q[0] and abs(A.decam_sec(i)[1]-q[1])<4})
                except Exception: pass
        o=[]
        for v in L.values():
            try: r=smap(v,ra0,de0,'180312',x[0])
            except Exception as e: print(v,repr(e)[:80]); continue
            if r is None: continue
            Z=np.nan_to_num(r[0]); pk=ins&(Z==maximum_filter(Z,7))&(Z>4.5); o+=[(float(E[a,b]),float(N[a,b]),float(Z[a,b])) for a,b in zip(*np.where(pk))]; print(x[0],v[1],'usable of region %.2f'%np.isfinite(r[0][ins]).mean(),'peaks',len(o),flush=True)
        out[x[0]]=o; json.dump(out,open(D9+'y18.json','w'))
        if len(out)>=2:
            K=list(out); a=np.array(out[K[0]]); de_,dn_=[(P[1][0]-ra0)*3600*cd,(P[1][1]-de0)*3600]
            for b in out[K[1]]:
                if len(a) and np.hypot(a[:,0]+de_-b[0],a[:,1]+dn_-b[1]).min()<.9: j=np.hypot(a[:,0]+de_-b[0],a[:,1]+dn_-b[1]).argmin(); print('  PAIR r r: E %.1f N %.1f S/N %.1f | %.1f %.1f %.1f'%(*a[j],*b),'RA %.5f Dec %.5f'%(ra0+a[j][0]/3600/cd,de0+a[j][1]/3600),'g S/N',[round(max([z for e,n,z in out[k] if np.hypot(e-a[j][0],n-a[j][1])<2.],default=0),1) for k in K[2:]],flush=True)
