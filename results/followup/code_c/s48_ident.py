"""Do the published elements of NSC0004 (a, e, i, node, perihelion; anomaly not given) fit the S48 track? Every reading: elements about the barycentre or the Sun, or a, e, i
barycentric with node and perihelion heliocentric, at ten epochs. Only the anomaly is free. Then the date of perihelion is compared with r = q = 35.347 in the table."""
from s48_zfit import *; from s48_bary import el,MT; from scipy.optimize import least_squares,minimize_scalar
import warnings; warnings.filterwarnings('ignore')
T=dict(a=76.202,e=.53614,i=19.9861,node=46.342,peri=97.974); GS=link.GM*link.MASS[0]
def state(M,gm):
    E=M
    for _ in range(80): E-=(E-T['e']*np.sin(E)-M)/(1-T['e']*np.cos(E))
    a,e=T['a'],T['e']; n=np.sqrt(gm/a**3); x=np.array([a*(np.cos(E)-e),a*np.sqrt(1-e*e)*np.sin(E),0]); v=np.array([-a*np.sin(E),a*np.sqrt(1-e*e)*np.cos(E),0])*n/(1-e*np.cos(E)); w,O,i=np.radians([T['peri'],T['node'],T['i']]); Rz=lambda t:np.array([[np.cos(t),-np.sin(t),0],[np.sin(t),np.cos(t),0],[0,0,1]]); Rx=lambda t:np.array([[1,0,0],[0,np.cos(t),-np.sin(t)],[0,np.sin(t),np.cos(t)]]); R=Rx(np.radians(23.4392911))@Rz(O)@Rx(i)@Rz(w); return np.r_[R@x,R@v]
def par(M,ep,c):
    k=int(round(ep-orb.TG[0])); SUN=np.r_[orb.PG[k,0],(orb.PG[k+1,0]-orb.PG[k-1,0])/2]
    if c=='helio': y=state(M,GS)+SUN
    else: y=state(M,MT)
    if c=='mixed':
        y0=y; f=lambda q:(lambda y:[(el(y,MT)[0]-T['a'])*3,(el(y,MT)[1]-T['e'])*300,el(y,MT)[2]-T['i'],el(y-SUN,GS)[3]-T['node'],el(y-SUN,GS)[4]-T['peri'],((y-y0)@y0/np.linalg.norm(y0)**2)*0+ (el(y,MT)[5]-np.degrees(M)+180)%360-180])(y0*(1+q)); y=y0*(1+least_squares(f,np.zeros(6),x_scale=1e-3).x)
    s=link.propagate(y[:3],y[3:],ep,np.array([T0]),orb.TG[0],orb.PG,link.MASS)[0] if ep!=T0 else y; d=s[:3]-D.o0; r=d@D.F[2]; w=D.F@s[3:]; a,b=d@D.F[0]/r,d@D.F[1]/r; g=w[2]/r; return np.array([a,b,w[0]/r-a*g,w[1]/r-b*g,1/r,g])
n=np.sqrt(GS/T['a']**3); best=[]; best_b={}
for c in ('bary','helio','mixed'):
    for ep in (2456700.5,2457100.5,2457400.5,2457700.5,2458000.5,2458400.5,2459200.5,2460000.5,2461000.5):
        g=np.linspace(-.3,.3,121) if c!='mixed' else [best_b[ep]+x for x in (-.004,-.002,0,.002,.004)]; v=[]
        for M in g:
            p=par(M,ep,c); v.append(tess_chi2(p[None])[0] if p[4]>0 else 1e12)
        j=int(np.argmin(v)); o=minimize_scalar(lambda M:tess_chi2(par(M,ep,c)[None])[0],bounds=(g[max(j-1,0)],g[min(j+1,len(g)-1)]),method='bounded',options=dict(xatol=1e-8))
        if c=='bary': best_b[ep]=o.x
        p=par(o.x,ep,c); dd=D.pred(p)-D.Y; k=np.polyfit(D.t-D.t.mean(),dd,1)*link.AS; best.append((o.fun,c,ep,o.x,p)); print(c,'epoch',orb.Time(ep,format='jd').iso[:10],'TESS chi2 %.2f'%o.fun,'miss E,N arcsec',k[1].round(1),'rate',k[0].round(2),'perihelion passage %.2f'%orb.Time(ep-o.x/n,format='jd').jyear,'r %.3f'%link.elements(D,p)['r'],flush=True)
best.sort(key=lambda q:q[0]); np.save(W+'nsc0004.npy',np.array([q[4] for q in best]))
