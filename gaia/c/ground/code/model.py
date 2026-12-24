"""Logistic model of P(an opposition gives >=2 tracklet nights within 30 d) from measured recoveries of known objects
and measured pointings. Then discovery factor f, population simulation, HEALPix map."""
import pandas as pd,numpy as np,healpy as hp
from scipy.optimize import minimize
from eph import *
z=np.load('../pointings.npz'); C=z['cnt'].astype(float); codes=list(z['codes'])
deep=C[[codes.index(x) for x in 'G96 F51 F52 691 V00'.split()]][:,:,4].sum(0)
shal=C[[codes.index(x) for x in '703 T05 T08 M22 W68 R17 E12 926'.split()]][:,:,1].sum(0)
def feats(ra,dec,V,year):
    y=np.clip(year.astype(int),2010,2026)-2010; j=np.clip((dec+90).astype(int),0,179); i=np.clip(ra.astype(int),0,359)
    n1=np.log1p(deep[y,j,i]); n2=np.log1p(shal[y,j,i]); ab=np.abs(gal_b(ra,dec)); l=gal_l(ra,dec); lc=np.abs((l+180)%360-180)
    cr=np.exp(-ab/8); cen=np.clip((110-lc)/60,0,1); v=V-20
    return np.stack([np.ones_like(v),n1,n2,cr,cr*cen,v,n2*v,np.clip(-20-dec,0,40)/10,(year<2015)*1.],-1)
NAMES='const deep shallow crowd crowd_centre V-20 shallow*V south pre2015'.split()
sig=lambda x:1/(1+np.exp(-np.clip(x,-30,30)))
def fit(d,y):
    X=feats(d.ra.values,d.dec.values,d.V.values,d.year.values)
    f=lambda b:-(y*np.log(sig(X@b)+1e-12)+(1-y)*np.log(1-sig(X@b)+1e-12)).sum()+.05*(b[1:]**2).sum()
    b=minimize(f,np.zeros(X.shape[1]),method='BFGS').x; return b
d=pd.read_csv('../recov.csv',dtype={'obj':str}); d=d[d.V.between(18.5,21)&(d.year<2026.9)].reset_index(drop=True); y=d.ok2.values*1.
B=fit(d,y); 
def pdet(ra,dec,V,year,rub=0.):
    p=sig(feats(ra,dec,V,year)@B)*.97
    if rub: p=np.where((year>=2025.4)&(dec<5)&(np.abs(gal_b(ra,dec))>10),1-(1-p)*(1-rub),p)
    return p
if __name__=='__main__':
    print(dict(zip(NAMES,B.round(2))))
    # held-out check: fit on half of the objects, predict other half
    h=d.obj.map(lambda o:hash(o+'x')%2 if False else sum(map(ord,o))%2).values==0; P=np.zeros(len(d))
    for m in (h,~h): 
        b=fit(d[~m],y[~m]); P[m]=sig(feats(*[d[m][c].values for c in ('ra','dec','V','year')])@b)
    d['p']=P; d['ab']=d.b.abs(); d['cen']=(d.l<60)|(d.l>300)
    print('held-out, predicted vs seen'); print(d.groupby(['cen',pd.cut(d.ab,[0,5,10,15,25,90])],observed=True)[['p','ok2']].mean().join(d.groupby(['cen',pd.cut(d.ab,[0,5,10,15,25,90])],observed=True).size().rename('n')).round(2))
    print(d[d.ab>15].groupby(pd.cut(d.dec,[-90,-40,-30,-20,0,20,90]),observed=True)[['p','ok2']].mean().round(2)); print(d.groupby(pd.cut(d.V,[18.5,19.5,20,20.5,21]),observed=True)[['p','ok2']].mean().round(2)); print(d[d.grp=='CEN'][['p','ok2']].mean())
    # discovery factor f from objects designated 2012-2026 at V 18.5-20.7, r<30 au (Centaur-like, q>5.45)
    D=pd.read_csv('../disc.csv',low_memory=False); D=D[(D.grp=='CEN')&D.V.between(18.5,20.8)&(D.r<30)&(D.yr>=2012)]
    jd=np.arange(2455197.5,2461390,5.); T=[]
    for _,r in D.iterrows():
        ra,dec,V,el,elo,rr,_x=obs(helio(r.a,r.e,r.i,r.om,r.w,r.ma,r.epoch,jd),jd,r.H)
        k=[k for k in range(15,len(jd)-1) if elo[k]==elo[max(0,k-25):k+26].max()]
        yy=2000+(jd[k]-2451544.5)/365.25; p=pdet(ra[k],dec[k],V[k],yy); p=np.where(V[k]>21,0,p); ok=V[k]<30
        n0=int(np.argmin(abs(yy-r.yr))); T.append((p[:n0],p[n0],p)); print(f"{r.full_name.strip():24s} {r.yr:.1f} V{r.V:.1f} i{r.i:.0f} p before:",p[:n0].round(2),'at',p[n0].round(2))
    def nll(f):
        s=0
        for a,b,full in T: s+=np.log(1-f*a+1e-9).sum()+np.log(f*b+1e-3)-np.log(1-np.prod(1-f*full)+1e-9)
        return -s
    F=np.arange(.02,1,.01); L=np.array([nll(f) for f in F]); k=L.argmin(); print('f best',F[k],'1-sigma',F[L<L[k]+.5][[0,-1]],'n',len(T))
