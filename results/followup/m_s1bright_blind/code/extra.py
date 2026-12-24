# (1) harder background: in every image take the best peak within 3 arcsec by itself (covers the case that the list was made from peaks)
from ana import *
from control import null,mean
from astropy.time import Time; from astropy.coordinates import get_body_barycentric,EarthLocation; import astropy.units as Un; from astropy.utils import iers
from scipy.optimize import least_squares
iers.conf.auto_download=False
A=[pickle.load(open(f'p_{k}.pkl','rb'))['A'] for k in KS]; r=np.random.default_rng(99); T_=[];pk=[[] for _ in KS]
def sc(uv):
    p=np.where(DISC,patch(A,uv),np.nan); m=np.array([np.nanmax(q) if np.isfinite(q).any() else np.nan for q in p]); return m
while len(T_)<4000:
    uv=[]
    while len(uv)<10:
        q=r.uniform(-104,104,2)
        if np.hypot(*(mean-q).T).min()>=8: uv.append(q)
    m=sc(uv); n=np.isfinite(m).sum()
    if n>=6: T_.append(np.nansum(np.clip(m,-2,6))/np.sqrt(n)); [pk[i].append(m[i]) for i in range(10)]
T_=np.array(T_); print('free-peak background: median %.2f 99.9%% %.2f max %.2f'%(np.median(T_),np.quantile(T_,.999),T_.max()))
s11=sc(setpos()[11]); fp=[float(np.nanmean(np.array(pk[i])>=s11[i])) for i in range(10)]; print('set 11 free peaks',np.round(s11,1),'statistic %.2f'%(np.nansum(np.clip(s11,-2,6))/np.sqrt(np.isfinite(s11).sum())),'chance per image',np.round(fp,4)); 
# (2) one orbit around the Sun through my own measured places
J=json.load(open('detail_11.json')); d=pd.read_csv('places.csv'); q=d[d.set==11].set_index('image'); rows=[x for x in J['images'] if 'place' in x]
t=Time([f"2017-{q.loc[x['image']].mid_utc_2017}" for x in rows],scale='utc'); site=EarthLocation.of_site('ctio') if 0 else EarthLocation.from_geodetic(-70.80653*Un.deg,-30.16966*Un.deg,2207*Un.m)
sun=get_body_barycentric('sun',t).xyz.to_value(Un.au).T; ea=get_body_barycentric('earth',t).xyz.to_value(Un.au).T; ob=ea-sun+site.get_gcrs_posvel(t)[0].xyz.to_value(Un.au).T
jd=t.tdb.jd; t0=jd.mean(); GM=0.01720209895**2; cl=173.1446327
def prop(x,dt):
    r0=x[:3];v0=x[3:]; r_=np.linalg.norm(r0); al=2/r_-v0@v0/GM; s=dt*np.sqrt(GM)/r_; sg=r0@v0/np.sqrt(GM)
    def st(z):
        if z>1e-9: w=np.sqrt(z); return (1-np.cos(w))/z,(w-np.sin(w))/w**3
        if z<-1e-9: w=np.sqrt(-z); return (np.cosh(w)-1)/-z,(np.sinh(w)-w)/w**3
        return .5-z/24,1/6-z/120
    for _ in range(50):
        C,S=st(al*s*s); F=sg*s*s*C+(1-al*r_)*s**3*S+r_*s-np.sqrt(GM)*dt; dF=sg*s*(1-al*s*s*S)+(1-al*r_)*s*s*C+r_; h=F/dF; s-=h
        if abs(h)<1e-13: break
    C,S=st(al*s*s); return (1-s*s/r_*C)*r0+(dt-s**3*S/np.sqrt(GM))*v0
def pred(x):
    o=[]
    for i in range(len(jd)):
        lt=0
        for _ in range(3): p=prop(x,jd[i]-t0-lt)-ob[i]; R=np.linalg.norm(p); lt=R/cl
        o.append((np.degrees(np.arctan2(p[1],p[0]))%360,np.degrees(np.arcsin(p[2]/R)),R))
    return np.array(o)
def fit(ra,de,er):
    u=lambda a,b:np.array([np.cos(np.radians(b))*np.cos(np.radians(a)),np.cos(np.radians(b))*np.sin(np.radians(a)),np.sin(np.radians(b))]); B=None
    f=lambda x:(lambda P:np.concatenate([(P[:,0]-ra)*np.cos(np.radians(de))*3600/er,(P[:,1]-de)*3600/er]))(pred(x))
    for rho in(1,2,3,4.5,7,12,25):
        X=np.array([ob[i]+rho*u(ra[i],de[i]) for i in range(len(ra))]); cf=np.polyfit(jd-t0,X,1); x0=np.concatenate([cf[1],cf[0]])
        try: o=least_squares(f,x0,x_scale=[1,1,1,.01,.01,.01],method='trf',max_nfev=200)
        except Exception: continue
        if B is None or o.cost<B.cost: B=o
    return B,f(B.x)
er=np.array([np.hypot(max(x['err'],x['err_planted']),.02) for x in rows]); n=len(rows); out={}
for lab,ra,de in(('my places',np.array([x['place'][0] for x in rows]),np.array([x['place'][1] for x in rows])),('listed places',np.array([x['listed'][0] for x in rows]),np.array([x['listed'][1] for x in rows]))):
    b,f=fit(ra,de,er); P=pred(b.x); r_=np.linalg.norm(b.x[:3]); e_=np.stack([f[:n]*er,f[n:]*er],1); print(lab,'orbit chi2 %.1f for %d numbers less 6'%(2*b.cost,2*n),'distance from Earth %.2f to %.2f AU, from Sun %.2f AU'%(P[:,2].min(),P[:,2].max(),r_)); print((-e_).round(3).tolist()); out[lab]=dict(chi2=2*b.cost,n=2*n,res=(-e_).tolist(),dist=[P[:,2].min(),P[:,2].max()],sun=r_)
sd=[]
for i in range(n):
    s_=-ob[i]; s_=s_/np.linalg.norm(s_); a,b_=np.radians(rows[i]['place']); E=np.array([-np.sin(a),np.cos(a),0]); N=np.array([-np.sin(b_)*np.cos(a),-np.sin(b_)*np.sin(a),np.cos(b_)]); sd.append(float(np.degrees(np.arctan2(s_@E,s_@N))%360))
print('direction to the Sun (E of N)',np.round(sd,0)); ra=np.array([x['place'][0] for x in rows]);de=np.array([x['place'][1] for x in rows]); print('motion direction E of N between images',[round(float(np.degrees(np.arctan2((ra[i+1]-ra[i])*np.cos(np.radians(de[i])),de[i+1]-de[i]))%360)) for i in range(n-1)])
json.dump(dict(free_peak=dict(median=np.median(T_),q999=np.quantile(T_,.999),max=T_.max(),trials=len(T_),set11=float(np.nansum(np.clip(s11,-2,6))/np.sqrt(np.isfinite(s11).sum())),chance_per_image=fp),orbit=out,sun_dir=sd),open('extra.json','w'),default=float)
