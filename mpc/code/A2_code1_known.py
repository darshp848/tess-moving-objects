"""known asteroids near the fields: MPCORB, two-body cut, then own N-body integration, places to a few arcsec"""
import gzip,json,numpy as np,time
from jplephem.spk import SPK
from scipy.integrate import solve_ivp
from astropy.time import Time
K=SPK.open('/tmp/w/eph/de440s.bsp'); AU=149597870.7; GM=0.01720209895**2
def b(i,t):
    if i==399: return (K[0,3].compute(t)[:3]+K[3,399].compute(t)[:3])/AU
    if i==0: return K[0,10].compute(t)[:3]/AU
    return K[0,i].compute(t)[:3]/AU
MS={0:1.,1:1/6023600.,2:1/408523.71,3:1/328900.56,4:1/3098708.,5:1/1047.3486,6:1/3497.898,7:1/22902.98,8:1/19412.24}
F=json.load(open('/tmp/w/A2_c1/fields.json')); t0=time.time()
un=lambda c:int(c) if c.isdigit() else ord(c)-55
E=[];N=[]
for l in gzip.open('/tmp/w/known/MPCORB.DAT.gz','rt',errors='replace'):
    if len(l)<160 or l[20]!='K': continue
    try:
        H=float(l[8:13])
        if H>18.6 or not l[:5].strip(): continue
        e=l[20:25]; E.append((H,e,[float(x) for x in(l[26:35],l[37:46],l[48:57],l[59:68],l[70:79],l[92:103])])); N.append((l[:7].strip(),l[166:194].strip()))
    except ValueError: continue
from collections import Counter
ep=Counter(x[1] for x in E).most_common(1)[0][0]; T0=Time(f'20{un(ep[1])*10+un(ep[2]) if 0 else ep[1:3]}-{un(ep[3]):02d}-{un(ep[4]):02d}').jd; k=[i for i,x in enumerate(E) if x[1]==ep]; H=np.array([E[i][0] for i in k]); A=np.array([E[i][2] for i in k]); N=[N[i] for i in k]; print(len(k),ep,T0,time.time()-t0,flush=True)
M,w,om,i_,ec,a=A.T; M,w,om,i_=np.radians([M,w,om,i_]); n=np.sqrt(GM/a**3); ob=np.radians(84381.448/3600); cw,sw,co,so,ci,si=np.cos(w),np.sin(w),np.cos(om),np.sin(om),np.cos(i_),np.sin(i_)
p=np.array([co*cw-so*sw*ci,so*cw+co*sw*ci,sw*si]);q=np.array([-co*sw-so*cw*ci,-so*sw+co*cw*ci,cw*si]); rot=lambda v:np.array([v[0],v[1]*np.cos(ob)-v[2]*np.sin(ob),v[1]*np.sin(ob)+v[2]*np.cos(ob)]); p,q=rot(p),rot(q)
def kep(t):
    m=M+n*(t-T0); x=m+ec*np.sin(m)
    for _ in range(10): x=x-(x-ec*np.sin(x)-m)/(1-ec*np.cos(x))
    r=a*(1-ec*np.cos(x)); s=np.sqrt(1-ec**2); return p*a*(np.cos(x)-ec)+q*a*s*np.sin(x),(-p*a**2*n/r*np.sin(x)+q*a**2*n/r*s*np.cos(x))
S={}; use=np.zeros(len(k),bool)
for f,(ra,de,stn,t,hw) in F.items():
    jd=Time(t).tdb.jd; h,_=kep(jd); s=b(0,jd); e=b(399,jd); d=h+s[:,None]-e[:,None]; D=np.linalg.norm(d,axis=0); r=np.linalg.norm(h,axis=0); u=np.array([np.cos(np.radians(de))*np.cos(np.radians(ra)),np.cos(np.radians(de))*np.sin(np.radians(ra)),np.sin(np.radians(de))]); V=H+5*np.log10(r*D); z=np.where((u@d/D>np.cos(np.radians(4)))&(V<20.6))[0]; S[f]=(jd,z,u); use[z]=True
ix=np.where(use)[0]; print('integrate',len(ix),time.time()-t0,flush=True); P=dict(zip(ix,range(len(ix)))); m=len(ix)
h,v=kep(T0); s0=b(0,T0); vs=(b(0,T0+.05)-b(0,T0-.05))/.1; y0=np.r_[h[:,ix]+s0[:,None],v[:,ix]+vs[:,None]].ravel()
def acc(t,y):
    y=y.reshape(6,m); g=np.zeros((3,m))
    for j,mm in MS.items(): d=y[:3]-b(j,t)[:,None]; g-=GM*mm*d/(d*d).sum(0)**1.5
    return np.r_[y[3:],g].ravel()
ts=sorted({v[0] for v in S.values()},reverse=True); z=solve_ivp(acc,(T0,min(ts)-1),y0,method='DOP853',rtol=1e-9,atol=1e-11,t_eval=ts,max_step=40); O={}
for f,(jd,zz,u) in S.items():
    y=z.y[:,ts.index(jd)].reshape(6,m)[:,[P[x] for x in zz]]; e=b(399,jd); d=y[:3]-e[:,None]
    for _ in range(3): d=y[:3]-y[3:]*np.linalg.norm(d,axis=0)/173.1446-e[:,None]
    D=np.linalg.norm(d,axis=0); ra=np.degrees(np.arctan2(d[1],d[0]))%360; de=np.degrees(np.arcsin(d[2]/D)); r=np.linalg.norm(y[:3]-b(0,jd)[:,None],axis=0); V=H[zz]+5*np.log10(r*D)+.3; hw=F[f][4]
    I=[j for j in np.argsort(V) if abs(ra[j]-F[f][0])*np.cos(np.radians(de[j]))<hw+.02 and abs(de[j]-F[f][1])<hw+.02]; O[f]=[dict(num=N[zz[j]][0],name=N[zz[j]][1],V=float(V[j]),ra=float(ra[j]),dec=float(de[j])) for j in I]; print(f,len(I),[(o['num'],round(o['V'],1),round(o['ra'],3),round(o['dec'],3)) for o in O[f][:12]],flush=True)
json.dump(O,open('/tmp/w/A2_c1/known.json','w')); print(time.time()-t0)
