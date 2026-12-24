import jl; from jl import *; from maps import gaussian_filter,nmad
K=['c4d_190128_035636','c4d_190129_025055','c4d_190216_023302','c4d_190223_054347']; idx=np.random.default_rng(1).choice(4000,3000,replace=False); P1=c.places(S,[T0(M[k][3]) for k in K],l.site); FM={}
for k in K:
    D=np.load(glob.glob(D9+f'z_{k}_*.npz')[0])['D'].astype(float); W=(D!=0).astype(float); bad=np.isnan(M[k][0]); r=np.nanstd(np.where(W>0,D,np.nan),1); W[r>1.6*np.nanmedian(r)]=0; q=np.nanstd(np.where(W>0,D,np.nan),0); W[:,q>1.6*np.nanmedian(q)]=0; D=np.nan_to_num(D)*W; o=[]
    for t in (1.2,2.5,4.): p=t/STP; v=gaussian_filter(W,p); z=gaussian_filter(D,p)/np.sqrt(np.maximum(gaussian_filter(W,p/1.414),1e-3)); z[v<.4]=np.nan; o.append((z-np.nanmedian(z))/nmad(z))
    FM[k]=o
def val(o,f):
    r=[]
    for n,k in enumerate(K):
        a,d=M[k][1:3]; e=(P1[n][0][idx]-a)*3600*np.cos(np.radians(d))+o[0]; m=(P1[n][1][idx]-d)*3600+o[1]; i=np.rint((m+HY)/STP).astype(int); j=np.rint((e+HX)/STP).astype(int); z=FM[k][f]; ok=(i>=0)&(j>=0)&(i<z.shape[0])&(j<z.shape[1]); v=np.full(len(idx),np.nan); v[ok]=z[i[ok],j[ok]]; r.append(v)
    r=np.array(r); g=np.isfinite(r); n_=g.sum(0); s=np.where(n_>=2,np.nansum(r,0)/np.sqrt(np.maximum(n_,1)),-9); j=s.argmax(); return s[j],r[:,j].round(1).tolist()
def best(o): return max((val(o,f)+(f,) for f in range(3)),key=lambda x:x[0])
b=best((0,0)); g=np.random.default_rng(5); ct=np.array([best((g.choice([-1,1])*g.uniform(60,200),g.uniform(-25,25)))[0] for _ in range(200)]); print('best sum %.2f, nights (28 Jan r, 29 Jan r, 16 Feb i, 23 Feb z) %s, filter %s; controls median %.2f, 99%% %.2f, max %.2f, p %.3f'%(b[0],b[1],(1.2,2.5,4.)[b[2]],np.median(ct),np.percentile(ct,99),ct.max(),(1+(ct>=b[0]).sum())/201))
