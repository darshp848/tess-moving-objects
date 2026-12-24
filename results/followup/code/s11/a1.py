from env import *
from search import joint,followup as f
from search.clib import direct
from scipy.optimize import least_squares
from astropy.time import Time
F1,F2=stack.Field(D,'fast'),stack.Field(SC/'s0037_1_2','fast'); h1,S=pickle.load(open(SC/'orbit_h.pkl','rb')); h2=json.load(open(SC/'hit37.json')); fr=S['frame']; M=orbit.Model(F1,h1['x'],h1['y']); fa=joint.Far(F2,h2,fr); p0=S['chain'][S['chain_z'].argmax()]
T1=[M.path,F1,.9165]; T2=[fa.path,F2,h2.get('u',.78) or .78]
def seg(path,F,u,ed):
    # parts are measured on a straight-line-free template: the joint path only gives the motion inside each part
    Q=path(p0[None])[0]; t=F.t; g=np.clip(np.searchsorted(ed,t,'right')-1,0,len(ed)-2); k=np.arange(-16,17)*.12; X,Y=[a.ravel() for a in np.meshgrid(k,k)]; a,w=direct(F.N,F.D,Q[None,:,0]+X[:,None],Q[None,:,1]+Y[:,None],g.astype('i4'),len(ed)-1,clean.UN,clean.UD); O=[]
    for i in range(len(ed)-1):
        m=g==i
        if m.sum()<8 or w[:,i].mean()<8: continue
        s=a[:,i]/np.sqrt(np.maximum(w[:,i],1e-3))/u; j=s.argmax()
        if s[j]<4 or max(abs(X[j]),abs(Y[j]))>1.7: O.append((t[m].mean(),None,s[j])); continue
        q=(X-X[j])**2+(Y-Y[j])**2<.65**2; B=np.c_[np.ones(q.sum()),X[q],Y[q],X[q]**2,X[q]*Y[q],Y[q]**2]; c=np.linalg.lstsq(B,s[q],rcond=None)[0]; H=np.array([[2*c[3],c[4]],[c[4],2*c[5]]]); of=np.linalg.solve(H,-c[1:3]); cv=np.linalg.inv(-H*s[j]); wt=np.where(m,1,0); O.append((t[m].mean(),of,s[j],np.sqrt(np.diag(cv)),Q[m].mean(0)+of,m))
    return Q,O
e1=np.r_[np.linspace(F1.t[0],1610.3,6),np.linspace(1610.6,F1.t[-1]+.01,6)]; mid=F2.t[np.argmax(np.diff(F2.t))]+.01; e2=np.r_[np.linspace(F2.t[0],mid,6),np.linspace(mid+.01,F2.t[-1]+.01,6)]
out=[]; DAT=[]
for (path,F,u),ed,sec in ((T1,e1,11),(T2,e2,37)):
    Q,O=seg(path,F,u,ed); print('Sector',sec,'gap at',ed[5].round(2))
    for o in O:
        if o[1] is None: print('   BTJD',round(o[0],2),'S/N',round(float(o[2]),1),'not measured'); continue
        t,of,s,er,xy,m=o; wc=F.w; dr=(M.drift if sec==11 else fa.drift)[m].mean(0); ra,de=wc.all_pix2world([xy-dr],0)[0]; print('   BTJD',round(t,3),'S/N',round(float(s),1),'x y',xy.round(2),'+-',er.round(2),'RA',round(ra,5),'Dec',round(de,5),'error arcsec',np.round(er*21,1),'from the joint path px',of.round(2)); out.append(dict(sector=sec,btjd=float(t),sn=float(s),x=float(xy[0]),y=float(xy[1]),ex=float(er[0]),ey=float(er[1]),ra=float(ra),dec=float(de),err_arcsec=float(np.mean(er)*21))); DAT.append((path,m,of,er,Q))
json.dump(out,open(SC/'tesspos.json','w'))
G=[]
if len(sys.argv)>1: G=json.load(open(SC/sys.argv[1]))
from astropy.coordinates import EarthLocation; import astropy.units as u_
def obs(m):
    t=Time(m,format='mjd',scale='utc'); q=f.SITE['decam']; return t.tdb.jd,(known.eph()[0,3].compute(t.tdb.jd)+known.eph()[3,399].compute(t.tdb.jd))/known.AU+EarthLocation.from_geodetic(q[0]*u_.deg,q[1]*u_.deg,q[2]*u_.m).get_gcrs_posvel(t)[0].xyz.to_value(u_.au)
OB=[obs(g['mjd']) for g in G]; sc=np.array([2e-5,2e-5,1e-6,1e-6,2e-3,2e-6])
def res(P,flo):
    a={T1[0]:M.path(P),T2[0]:fa.path(P)}; R=[]
    for path,m,of,er,Q in DAT: d=(a[path][:,m]-Q[m]).mean(1)-of; R.append(d/np.hypot(er,flo))
    if G:
        q=orbit.pack(fr,P,np.zeros(len(P))); O=orbit.Orbits(q['bary'],q['jd'],min(j for j,_ in OB)-30,q['jd'].max()+30,h=8.)
        for g,(j,ob) in zip(G,OB): E,N=f.offsets(O.seen(j,ob)[0],g['ra'],g['dec']); R.append(np.c_[E,N]/g['sig'])
    return np.concatenate(R,1)
def E_of(P): return {k:float(v[0]) for k,v in orbit.pack(fr,P[None],np.zeros(1))['el'].items()}
for flo in (.05,.15,.3):
    x=p0.copy()
    for it in range(8):
        P=np.r_[x[None],x+np.diag(sc),x-np.diag(sc)]; R=res(P,flo); r=R[0]; J=((R[1:7]-R[7:13])/2).T; dx=np.linalg.lstsq(J,-r,rcond=None)[0]; x=x+dx*sc
        if np.abs(dx).max()<1e-3: break
    r=res(x[None],flo)[0]; C=np.linalg.inv(J.T@J); e0=E_of(x); De={k:[(E_of(x+sc*np.eye(6)[i])[k]-E_of(x-sc*np.eye(6)[i])[k])/2 for i in range(6)] for k in ('e','q','i','node','peri','r')}
    print('position floor',flo,'px: chi2',round((r**2).sum(),1),'numbers',len(r),'|',{k:(round(e0[k],4),'+-',round(float(np.sqrt(np.array(v)@C@np.array(v))),4)) for k,v in De.items()})
    # chi2 for bound / fixed e: scan
    np.savez(SC/f'lsq_{len(G)}_{flo}.npz',x=x,C=C,sc=sc)
