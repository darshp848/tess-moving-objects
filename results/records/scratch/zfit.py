import sys,json,pickle,numpy as np,time; sys.path.insert(0,'/home/user/tess-moving-objects'); S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
from search import orbit,known,followup as f; from astropy.time import Time; from astropy.coordinates import EarthLocation; import astropy.units as u
h,P=pickle.load(open(S+'j4b.pkl','rb')); fr=P['frame']; ch=P['chain']; Dt=np.load(S+'p4_cut.npz'); names=[k[2:] for k in Dt if k.startswith('m_')]; sel=sys.argv[1] if len(sys.argv)>1 else 'all'; T0=2457000+P['t0']; mj0=T0-2400000.5
I=[(Dt['m_'+k],Dt[k],k.split('_')[3]) for k in names]; W=dict(all=(-9e9,9e9),near=(-32,32),A=(-600,-33),B=(200,560),C=(560,930),D=(930,1300),E=(1300,1900),notnear=(-9e9,9e9))[sel]; I=[q for q in I if W[0]<=q[0][0]-mj0<=W[1] and not (sel=='notnear' and abs(q[0][0]-mj0)<33)]; I.sort(key=lambda q:q[0][0]); H=I[0][1].shape[1]//2; psi=np.array([q[1][0] for q in I]); phi=np.array([q[1][1] for q in I]); w=np.array([np.median(b) for b in phi]); n=len(I)
s_=f.SITE['ztf']; loc=EarthLocation.from_geodetic(s_[0]*u.deg,s_[1]*u.deg,s_[2]*u.m); t=Time([q[0][0] for q in I],format='mjd',scale='utc'); jd=t.tdb.jd; ob=((known.eph()[0,3].compute(jd)+known.eph()[3,399].compute(jd))/known.AU).T+loc.get_gcrs_posvel(t)[0].xyz.to_value(u.au).T; ra0=np.array([q[0][1] for q in I]); de0=np.array([q[0][2] for q in I]); c=np.cos(np.radians(de0))
def pos(p):
    q=orbit.pack(fr,p,np.zeros(len(p))); O=orbit.Orbits(q['bary'],q['jd'],min(jd.min(),q['jd'].min())-20,max(jd.max(),q['jd'].max())+20,h=8.); E=np.empty((n,len(p))); N=E.copy()
    for i in range(n): a,d=known.unit2sky(O.seen(jd[i],ob[i])[0]); E[i]=((a-ra0[i]+180)%360-180)*c[i]*3600; N[i]=(d-de0[i])*3600
    return E,N
def val(E,N,off=(0,0),A=(None,None)):
    y=N+off[1]+H; x=E+off[0]+H; ok=(x>0)&(x<2*H-1)&(y>0)&(y<2*H-1); x=np.clip(x,0,2*H-1.01); y=np.clip(y,0,2*H-1.01); i=np.arange(n)[:,None]; a,b=x.astype(int),y.astype(int); u_,v=x-a,y-b; g=lambda M:((1-v)*((1-u_)*M[i,b,a]+u_*M[i,b,a+1])+v*((1-u_)*M[i,b+1,a]+u_*M[i,b+1,a+1]))*ok
    return g(psi),g(phi)
def sn(E,N,off=(0,0)): a,b=val(E,N,off); return a.sum(0)/np.sqrt(np.maximum(b.sum(0),1e-9))
if __name__=='__main__':
    rng=np.random.default_rng(0); p=ch[rng.choice(len(ch),12000,replace=False)]; E=[];N=[]
    for k in range(0,len(p),2000): a,b=pos(p[k:k+2000]); E.append(a); N.append(b)
    E,N=np.concatenate(E,1),np.concatenate(N,1); print(sel,'images',n,'days',[int((I==0) if 0 else 0)],'weight by season',{k:round(float(w[(jd-T0>=a)&(jd-T0<b)].sum()/w.sum()),2) for k,(a,b) in dict(A=(-600,-33),near=(-33,33),B=(33,560),C=(560,930),D=(930,1300),E=(1300,1900)).items()})
    # rigid offset allowed (TESS astrometry), +-10 arcsec, same for controls at shifted places
    G=[(x,y) for x in range(-10,11,2) for y in range(-10,11,2) if x*x+y*y<=100]
    def best(o): 
        v=[sn(E,N,(o[0]+a,o[1]+b)) for a,b in G]; j=np.unravel_index(np.argmax(v),(len(G),E.shape[1])); return v[j[0]][j[1]],G[j[0]],j[1]
    s,g,j=best((0,0)); off=[]
    while len(off)<60:
        o=rng.uniform(-45,45,2)
        if 24<np.hypot(*o)<48: off.append(best(o)[0])
    off=np.array(off); print('  best S/N %.2f at rigid offset'%s,g,'controls median %.2f max %.2f p %.3f'%(np.median(off),off.max(),(1+(off>=s).sum())/61)); a,b=val(E[:,j:j+1],N[:,j:j+1],g); d=jd-T0; print('  by season',{k:(round(float(a[m].sum()/np.sqrt(b[m].sum())),1),int(m.sum())) for k,(l,u2) in dict(A=(-600,-33),near=(-33,33),B=(33,560),C=(560,930),D=(930,1300),E=(1300,1900)).items() if (m:=(d>=l)&(d<u2)).any()},'r %.2f'%(25-2.5*np.log10(a.sum()/b.sum())))
