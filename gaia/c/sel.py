import pandas as pd,numpy as np
d=pd.read_csv('sb/sbdb.csv',low_memory=False)
for c in 'epoch e a q tp H G M1 K1 om w i data_arc'.split():d[c]=pd.to_numeric(d[c],errors='coerce')
k=0.01720209895
T=np.arange(2456860.,2458870,30)
def rad(q,e,tp):
    dt=T-tp
    if abs(e-1)<1e-3:
        W=3*k*dt/np.sqrt(2*q**3)/2;y=np.cbrt(W+np.sqrt(W*W+1));t=y-1/y;return q*(1+t*t)
    a=q/(1-e)
    if e<1:
        M=(k*a**-1.5*dt+np.pi)%(2*np.pi)-np.pi;E=M+e*np.sign(M)*.85
        for _ in range(60):E=E-np.clip((E-e*np.sin(E)-M)/(1-e*np.cos(E)),-.5,.5)
        return a*(1-e*np.cos(E))
    M=k*(-a)**-1.5*dt;F=np.arcsinh(M/e)
    for _ in range(60):F=F-(e*np.sinh(F)-F-M)/(e*np.cosh(F)-1)
    return a*(1-e*np.cosh(F))
rmin=[];vb=[];vt=[];rb=[]
for r in d.itertuples():
    R=rad(r.q,r.e,r.tp);ok=(R>5.4)&(R<30.5)
    if not ok.any():rmin.append(np.nan);vb.append(99);vt.append(99);rb.append(np.nan);continue
    D=np.maximum(R-1,.1);V=np.where(ok,r.H+5*np.log10(R*D),99);j=np.nanargmin(V) if np.isfinite(r.H) else 0
    rmin.append(R[ok].min());rb.append(R[j]);vb.append(np.nanmin(V) if np.isfinite(r.H) else 99)
    vt.append(np.nanmin(np.where(ok,r.M1+5*np.log10(D)+r.K1*np.log10(R),99)) if np.isfinite(r.M1+r.K1) else 99)
d['rmin']=rmin;d['Vbest']=vb;d['Vtot']=vt;d['rbest']=rb
d.to_csv('sb/sel0.csv',index=False)
s=d[d.rmin.notna()];print(len(s))
b=[0,17,18,19,20,20.5,21,21.5,22,23,98]
print(pd.crosstab(s['class'],pd.cut(s.Vbest,b)).to_string());print(pd.crosstab(s['class'],pd.cut(s.Vtot,b)).to_string())
