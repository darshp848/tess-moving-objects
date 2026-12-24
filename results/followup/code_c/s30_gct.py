"""Identity test. The published elements of GCT0088 (five numbers, no place along the orbit, epoch and centre not stated) are used as they are;
only the time of perihelion is free. S/N of the ZTF season and chi2 of the TESS track along that orbit."""
from s30_zfit import *; from scipy.optimize import minimize_scalar
EL=dict(a=24.163,e=.4885,i=29.193,node=44.377,peri=294.616)
MT=link.GM*(link.MASS.sum())
def state(el,M,gm):
    E=M
    for _ in range(60): E-=(E-el['e']*np.sin(E)-M)/(1-el['e']*np.cos(E))
    a,e=el['a'],el['e']; n=np.sqrt(gm/a**3); x=np.array([a*(np.cos(E)-e),a*np.sqrt(1-e*e)*np.sin(E),0]); v=np.array([-a*np.sin(E),a*np.sqrt(1-e*e)*np.cos(E),0])*n/(1-e*np.cos(E))
    w,O,i=np.radians([el['peri'],el['node'],el['i']]); Rz=lambda t:np.array([[np.cos(t),-np.sin(t),0],[np.sin(t),np.cos(t),0],[0,0,1]]); Rx=lambda t:np.array([[1,0,0],[0,np.cos(t),-np.sin(t)],[0,np.sin(t),np.cos(t)]]); R=Rx(np.radians(23.4392911))@Rz(O)@Rx(i)@Rz(w); return R@x,R@v
def par(el,M,ep,centre):
    k=int(round(ep-orb.TG[0])); x,v=state(el,M,link.GM*link.MASS[0] if centre=='helio' else MT)
    if centre=='helio': x=x+orb.PG[k,0]; v=v+(orb.PG[k+1,0]-orb.PG[k-1,0])/2
    s=link.propagate(x,v,ep,np.array([T0]),orb.TG[0],orb.PG,link.MASS)[0] if ep!=T0 else np.r_[x,v]; d=s[:3]-D.o0; r=d@D.F[2]; w=D.F@s[3:]; a,b=d@D.F[0]/r,d@D.F[1]/r; g=w[2]/r; return np.array([a,b,w[0]/r-a*g,w[1]/r-b*g,1/r,g])
R=[r for r in json.load(open(W+'zl_season.json')) if r['info']<33554432 and r['maglim']>=19.0]; S=Set(R,np.load(W+'ch1.npy')); print(S.n,'images')
best=np.load(W+'best3.npy'); tgt=orb.sky(best[None],[orb.obs(MJ0,'geo')])[0][:,0]
G=[(x*1.,y*1.) for x in range(-6,7) for y in range(-6,7) if np.hypot(x,y)<=6]
for c in ('bary','helio'):
    for ep in (2456885.5,2457600.5,2458200.5,2458800.5,T0,2459200.5,2460000.5,2460653.5,2461000.5,2461200.5):
        f=lambda M:np.hypot(*((orb.sky(par(EL,M,ep,c)[None],[orb.obs(MJ0,'geo')])[0][:,0]-tgt)*3600))
        m=np.linspace(0,.7,71)+(ep-T0)*np.sqrt(link.GM/EL['a']**3)*1.; v=[f(q) for q in m]; j=int(np.argmin(v)); o=minimize_scalar(f,bounds=(m[max(j-1,0)],m[min(j+1,70)]),method='bounded',options=dict(xatol=1e-9)); p=par(EL,o.x,ep,c); q=par(EL,o.x,ep,c)[None]
        EN=S.en(q); z=[S.sn(None,g,EN)[0][0] for g in G]; k=int(np.argmax(z)); d=S.sub(abs(S.day)<33); E2=d.en(q); z2=[d.sn(None,g,E2)[0][0] for g in G]; k2=int(np.argmax(z2)); el=link.elements(D,p)
        print(c,'epoch %.1f'%ep,'M %.3f'%np.degrees(o.x),'miss at mid-time %.1f arcsec'%o.fun,'S/N season %.1f at shift'%z[k],G[k],'S/N +-32 d %.1f at'%z2[k2],G[k2],'TESS chi2 %.1f'%tess_chi2(q)[0],'r %.3f a %.3f e %.4f at T0'%(el['r'],el['a'],el['e']),flush=True)
