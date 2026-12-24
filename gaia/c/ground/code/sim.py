"""Simulated Centaurs with V 19.5-20.5 at their 2017 opposition: chance to be still unlisted at end of 2026. Map at 2017.5."""
import numpy as np,pandas as pd,healpy as hp,sys
from eph import *
from model import pdet
rng=np.random.default_rng(5); N=900000; F0=.43
k=pd.read_csv('/home/user/w/sb/sbdb.csv',low_memory=False)
for c in 'H e a q i om w ma epoch'.split(): k[c]=pd.to_numeric(k[c],errors='coerce')
K0=k[(k.q>5.45)&(k.q<30)&(k.e<1)&k.H.notna()&k.ma.notna()]; pool=K0[K0.a<30.1]
# weight of each known (a,e): inverse of its mean detectability at fixed V, so nearby orbits are not counted twice
MM=np.linspace(0,2*np.pi,181)[:-1]; EE=kepler(MM[None,:],pool.e.values[:,None]); RR=pool.a.values[:,None]*(1-pool.e.values[:,None]*np.cos(EE)); RR=np.where(RR<2,2,RR)
ow=1/np.mean(10**(-.42*5*np.log10(RR*(RR-1))),1); j=rng.integers(0,len(pool),N); a,e=pool.a.values[j],pool.e.values[j]
i=np.degrees(np.arccos(rng.uniform(-1,1,N))); om,w,ma=rng.uniform(0,360,(3,N)); T0=2457936.5
def opp(year,A,H):
    "position at the opposition nearest to mid-year"
    t0=2451544.5+(year-2000)*365.25; t=np.full(len(A[0]),t0+182.)
    for _ in range(3):
        h=helio(*A,T0,t); lon=np.degrees(np.arctan2(h[:,1],h[:,0]))%360; doy=(79.5+(lon-180)*365.25/360)%365.25; t=t0+doy
    ra,dec,V,el,elo,r,D=obs(helio(*A,T0,t),t,H); return ra,dec,V,2000+(t-2451544.5)/365.25,r,el
A=(a,e,i,om,w,ma); _,_,V1,_,r,_=opp(2017,A,np.zeros(N)); H=rng.uniform(19.5,20.5,N)-V1
wt=(np.exp(-i**2/(2*18.**2))+.01)*10**(.42*(H-10))*ow[j]; ok=(r>5.5)&(r<30)&np.isfinite(wt)
A=tuple(x[ok] for x in A); H,wt,r=H[ok],wt[ok],r[ok]; n=len(H)
S={s:np.ones(n) for s in ('base','no_rubin','rubin06','f33','f54')}; H_={};inb=[];ins=[];P=[]
for y in range(2010,2027):
    ra,dec,V,yy,_,_=opp(y,A,H)
    p=np.where(V<21,pdet(ra,dec,V,yy),0); done=(yy<2026.75)
    def rub(q): return np.where((yy>=2025.4)&(yy<2026.6)&(dec<0)&(np.abs(gal_b(ra,dec))>10),q,0)
    for s,f,q in (('base',F0,.3),('no_rubin',F0,0),('rubin06',F0,.6),('f33',.33,.3),('f54',.54,.3)): S[s]*=(1-f*p*done)*(1-rub(q))
    inb.append(np.abs(gal_b(ra,dec))<15); ins.append(dec<-30); P.append((p>.5)&done)
    if y in (2016,2018,2020,2022,2024): H_[y]=S['base'].copy()
    if y==2017: R17,D17=ra,dec
inb,ins,P=np.array(inb),np.array(ins),np.array(P)
ra,dec,V,el,elo,_,_=obs(helio(*A,T0,np.full(n,T0)),np.full(n,T0),H); b=gal_b(ra,dec); l=gal_l(ra,dec); lc=np.abs((l+180)%360-180)
m=lambda x,q=slice(None):np.average(x[q],weights=wt[q])
print('all-sky hidden fraction',{s:round(m(v),4) for s,v in S.items()})
# normalisation from known objects
D=pd.read_csv('../disc.csv',low_memory=False).drop_duplicates('pdes').set_index('pdes').yr
kn=[]; 
AK=tuple(K0[c].values for c in ('a','e','i','om','w')); 
t=np.full(len(K0),T0); mm=np.degrees(np.radians(K0.ma.values)+K*K0.a.values**-1.5*(T0-K0.epoch.values))
rk,dk,Vk,_,rrk,ek=opp(2017,AK+(mm,),K0.H.values); s=(Vk>19.5)&(Vk<20.5)&(rrk<30)&(rrk>5.5); bk=np.abs(gal_b(rk,dk)); lk=gal_l(rk,dk); lck=np.abs((lk+180)%360-180)
ab_=np.abs(b); NK=s.sum(); h=m(S['base']); print('known objects with V19.5-20.5 r5.5-30 at 2017 opposition',NK,'-> unlisted',{q:round(NK*m(v)/(1-m(v)),2) for q,v in S.items()})
yk=D.reindex(K0.pdes.astype(str)[s]).fillna(2000).values; hh=m(S['base'])
for q in (2016,2018,2020,2022,2024): print(f'  check: designated after end of {q}: seen {(yk>q+1).sum()} of {NK}; model expects {NK*(m(H_[q])-hh)/(1-hh):.1f}')
mg=np.abs(gal_b(rk[s],dk[s]))<15; print('  known now with |b|<15:',mg.sum(),'dec<-30:',(dk[s]<-30).sum(),'model |b|<15',round(NK*np.average(ab_<15,weights=wt*(1-S['base'])),1),'dec<-30',round(NK*np.average(dec<-30,weights=wt*(1-S['base'])),1)); ik=K0.i.values[s]; print('  median i known',np.median(ik),'i>30:',(ik>30).sum(),'model',round(NK*np.average(A[2]>30,weights=wt*(1-S['base'])),1))
print('median r known',np.median(rrk[s]),'sim',np.quantile(rng.choice(r,50000,p=wt/wt.sum()),[.16,.5,.84]))
ab=np.abs(b)
reg={'|b|<10 centre side (l<60,>300)':(ab<10)&(lc<60),'|b|10-20 centre side':(ab>=10)&(ab<20)&(lc<60),'|b|<10 elsewhere':(ab<10)&(lc>=60),'|b|10-20 elsewhere':(ab>=10)&(ab<20)&(lc>=60),'|b|>20 dec<-45':(ab>=20)&(dec<-45),'|b|>20 dec -45..-30':(ab>=20)&(dec<-30)&(dec>=-45),'|b|>20 dec -30..-20':(ab>=20)&(dec<-20)&(dec>=-30),'|b|>20 dec -20..+60':(ab>=20)&(dec<60)&(dec>=-20),'|b|>20 dec>60':(ab>=20)&(dec>=60)}
tot=(wt*S['base']).sum(); rows=[]
for q,M in reg.items(): rows.append((q,round(41253*np.mean(0) if 0 else 0),round(wt[M].sum()/wt.sum(),3),round(m(S['base'],M),4),round(m(S['f54'],M)*1.,4),round(m(S['f33'],M),4),round((wt*S['base'])[M].sum()/tot,3)))
print(pd.DataFrame(rows,columns='region x pop_share hidden hidden_f54 hidden_f33 share_of_hidden'.split()).drop(columns='x').to_string())
for lo,hi in [(5.5,8),(8,12),(12,18),(18,30)]:
    M=(r>=lo)&(r<hi); g=M&(ab<15); u=M&(dec<-30)
    print(f"r {lo}-{hi}: pop {wt[M].sum()/wt.sum():.2f} hidden {m(S['base'],M):.4f} | in |b|<15 at 2017.5: mean oppositions inside of 17: {m(inb.sum(0),g):.1f}, all 17 inside {m(inb.all(0)*1.,g):.2f}, hidden {m(S['base'],g):.3f} | dec<-30: mean {m(ins.sum(0),u):.1f}, all {m(ins.all(0)*1.,u):.2f}, hidden {m(S['base'],u):.3f}")
g=(ab<15); u=dec<-30; print('all r |b|<15: mean inside',m(inb.sum(0),g),'all17',m(inb.all(0)*1.,g),' dec<-30',m(ins.sum(0),u),m(ins.all(0)*1.,u))
e_=P.sum(0); print('number of oppositions with p>0.5: 0:',m((e_==0)*1.),' 1-3:',m(((e_>0)&(e_<4))*1.),' >=10:',m((e_>=10)*1.))
# map
ns=8; np_=hp.nside2npix(ns); px=hp.ang2pix(ns,ra,dec,lonlat=True); W=np.bincount(px,wt,np_); cnt=np.bincount(px,minlength=np_)
sc=lambda v:np.bincount(px,wt*v,np_)/W
pr,pd_=hp.pix2ang(ns,np.arange(np_),lonlat=True); pb=gal_b(pr,pd_); pl=gal_l(pr,pd_); plc=np.abs((pl+180)%360-180)
sl=np.sin(np.radians(pd_))*np.cos(EPS)-np.cos(np.radians(pd_))*np.sin(EPS)*np.sin(np.radians(pr)); pe=np.degrees(np.arcsin(sl))
# mean nights per year 2014-26 from pointing files
z=np.load('../pointings.npz'); C=z['cnt'].astype(float); co=list(z['codes']); gd,gr=np.meshgrid(np.arange(-89.5,90),np.arange(.5,360),indexing='ij'); gp=hp.ang2pix(ns,gr.ravel(),gd.ravel(),lonlat=True); gw=np.cos(np.radians(gd)).ravel()
dp=C[[co.index(x) for x in 'G96 F51 F52 691 V00'.split()]][:,4:,4].sum(0).mean(0).ravel(); av=np.bincount(gp,dp*gw,np_)/np.bincount(gp,gw,np_)
def why(q):
    B=abs(pb[q]); d=pd_[q]
    if d<-45: return 'south of dec -45: no deep moving-object survey before Rubin'+(' and in the Milky Way' if B<15 else '')
    if B<20 and plc[q]<70: return 'Milky Way, centre side: hardly pointed at and crowded'
    if B<15: return 'Milky Way, outer part: few deep nights, crowded'
    if d<-30: return 'dec -45 to -30: few deep nights'
    if d<-20: return 'dec -30 to -20: fewer deep nights'
    if d>70: return 'far north: fewer deep nights'
    return 'covered in most years'
o=pd.DataFrame(dict(pix_ring=np.arange(np_),ra=pr.round(3),dec=pd_.round(3),b=pb.round(2),ecl_lat=pe.round(2),score=sc(S['base']).round(4),score_low=sc(S['f54']*0+np.minimum(S['f54'],S['rubin06'])).round(4),score_high=sc(np.maximum(S['f33'],S['no_rubin'])).round(4),deep_nights_per_year=av.round(1),share_of_unlisted=(np.bincount(px,wt*S['base'],np_)/tot).round(6),n_sim=cnt,reason=[why(q) for q in range(np_)]))
o.to_csv('../sky_score_nside8_ring.csv',index=False); print(o.score.describe()); print(o.sort_values('score',ascending=False).head(12).to_string())
q=o.sort_values('score',ascending=False); print('area of score>0.3,>0.1,>0.03 (deg2)',[(o.score>x).sum()*41253/768 for x in (.3,.1,.03)],'share of unlisted there',[o.share_of_unlisted[o.score>x].sum().round(2) for x in (.3,.1,.03)])
np.savez('../simmap.npz',known=np.stack([rk[s],dk[s]]))
