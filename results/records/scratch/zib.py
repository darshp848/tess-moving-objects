import sys,os,pickle,json,time,numpy as np, concurrent.futures as cf
S=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=['/home/user/tess-moving-objects',S+'/tools/b']
os.environ['NUMBA_NUM_THREADS']='1'; os.nice(5)
from search import orbit,known
import archives as A, ztf_stack as Z
from astropy.time import Time; from astropy.coordinates import EarthLocation; import astropy.units as u
w=sys.argv[1]; days=float(sys.argv[2]); h,P=pickle.load(open(f'{S}/{w}.pkl','rb')); _r=np.random.default_rng(3); _k=_r.choice(len(P['chain']),8000,replace=False); _q=orbit.pack(P['frame'],P['chain'][_k],P['chain_z'][_k]); P['bary'],P['jd']=_q['bary'],_q['jd']; b=P['best']; mj0=2457000+P['t0']-2400000.5
el=A.state_to_elements(b['helio'][0,:3],b['helio'][0,3:],b['jd'][0]-2400000.5); print({k:round(float(v),4) for k,v in el.items()})
rows=[r for r in json.load(open(S+'/p3_ztf.json')) if abs(r['mjd']-mj0)<days]; from collections import Counter; print(Counter((r['archive']) for r in rows)); json.dump(rows,open(f'{S}/{w}_exp.json','w'))
O=orbit.Orbits(P['bary'],P['jd'],2400000.5+mj0-days-5,2400000.5+mj0+days+5); pal=EarthLocation.from_geodetic(-116.863*u.deg,33.356*u.deg,1712*u.m)
def cloud(m):
    t=Time(m,format='mjd',scale='utc'); jd=t.tdb.jd; ob=known.eph()[0,3].compute(jd)/known.AU+known.eph()[3,399].compute(jd)/known.AU+pal.get_gcrs_posvel(t)[0].xyz.to_value(u.au)
    ra,dec=known.unit2sky(O.seen(jd,ob)[0]); return ra,dec
for r in rows:
    ra,dec=cloud(r['mjd']+r['exptime']/2/86400); r['ra'],r['dec']=float(np.median(ra)),float(np.median(dec)); r['E']=(ra-r['ra'])*3600*np.cos(np.radians(r['dec'])); r['N']=(dec-r['dec'])*3600; r['spread']=float(np.percentile(np.hypot(r['E'],r['N']),95))
z=[r for r in rows if r['archive']=='ztf']; print('ztf',len(z),Counter(r['filt'] for r in z),'spread 95% arcsec',[round(min(r['spread'] for r in z),1),round(max(r['spread'] for r in z),1)],'mjd',[round(r['mjd']-mj0,1) for r in z][::max(1,len(z)//20)])
for r in rows:
    if r['archive']!='ztf': print(r['archive'],r['image'],round(r['mjd']-mj0,1),r['filt'],r['exptime'],round(r['ra'],4),round(r['dec'],4),round(r['spread'],1))
REG=10; INN=140; lim=max(np.abs(np.r_[r['E'],r['N']]).max() for r in z) if z else 0; pad=int(lim)+2; half=INN+pad; print('pad',pad)
def one(r):
    try: return Z.load(r,r['ra'],r['dec'],half)
    except Exception as e: return f'{type(e).__name__}: {e}'[:80]
t0=time.time()
with cf.ThreadPoolExecutor(6) as ex: L=list(ex.map(one,z))
ok=[i for i,q in enumerate(L) if not isinstance(q,str)]; print('loaded',len(ok),'failed',Counter(q for q in L if isinstance(q,str)).most_common(4),round(time.time()-t0),'s',flush=True)
psi,phi=(np.array([L[i][k] for i in ok]) for k in (0,1)); s1=psi/np.sqrt(np.maximum(phi,1e-12)); nm=1.4826*np.median(abs(s1),axis=(1,2)); nm[nm==0]=1; phi/=(nm**2)[:,None,None]; psi/=(nm**2)[:,None,None]; s1/=nm[:,None,None]; m=abs(s1)>8; psi[m]=0; phi[m]=0
sx=np.array([1.5*np.rint(z[i]['E']/1.5) for i in ok]).T.astype(np.int64); sy=np.array([1.5*np.rint(z[i]['N']/1.5) for i in ok]).T.astype(np.int64); U=np.unique(np.c_[sx,sy],axis=0); n=len(ok); sx,sy=np.ascontiguousarray(U[:,:n]),np.ascontiguousarray(U[:,n:]); print('distinct tracks',len(U),flush=True)
sn,bt=Z.stack(psi,phi,sx,sy,pad); c=sn.shape[0]//2; yy,xx=np.mgrid[-REG:REG+1,-REG:REG+1]; dk=xx**2+yy**2<=REG**2; out=[]
for j in range(-(INN//(2*REG))+1,INN//(2*REG)):
    for i in range(-(INN//(2*REG))+1,INN//(2*REG)):
        y,x=c+2*REG*j,c+2*REG*i; q=np.where(dk,sn[y-REG:y+REG+1,x-REG:x+REG+1],-99); k=np.unravel_index(q.argmax(),q.shape); out.append((i==0 and j==0,float(q[k]),i*2*REG+k[1]-REG,j*2*REG+k[0]-REG,y-REG+k[0],x-REG+k[1]))
on=next(o for o in out if o[0]); off=np.array([o[1] for o in out if not o[0]]); T=bt[on[4],on[5]]; f=np.arange(n); yy=on[4]+pad+sy[T]; xx=on[5]+pad+sx[T]; a,b_=psi[f,yy,xx],phi[f,yy,xx]
print('ON S/N',round(on[1],2),'offset arcsec E,N',on[2],on[3],'mag',round(25-2.5*np.log10(max(a.sum()/b_.sum(),1e-9)),2),'5 sigma limit',round(25-2.5*np.log10(5/np.sqrt(b_.sum())),2),'OFF regions',len(off),'max',off.max().round(2),'median',np.median(off).round(2),'p',(1+(off>=on[1]).sum())/(1+len(off)))
g=b_>0; e=a[g]/np.sqrt(b_[g]); print('images used',g.sum(),'single-image S/N',np.sort(e)[::-1][:8].round(1),'halves',[(a[q].sum()/np.sqrt(b_[q].sum())).round(2) for q in (f%2==0,f%2==1,f<n//2,f>=n//2)])
# injections at off places, along random allowed orbits
rg=np.random.default_rng(9); q0=REG+3; sig=1.2; 
for mag in (21.3,21.6,21.9,22.2):
    F=10**(.4*(25-mag)); res=[]
    for trial in range(40):
        a_,b2=rg.integers(-(INN-q0-2),INN-q0-1,2)
        if np.hypot(a_,b2)<25: continue
        t_=rg.integers(len(U)); dy_,dx_=rg.uniform(-5,5,2); w_=q0+pad; H=s1.shape[1]//2
        ys=slice(H+a_-w_,H+a_+w_+1); xs=slice(H+b2-w_,H+b2+w_+1); Ps=psi[:,ys,xs].copy(); Ph=phi[:,ys,xs].copy(); gy,gx=np.mgrid[-w_:w_+1,-w_:w_+1]
        for i in range(n): Ps[i]+=F*Ph[i]*np.exp(-((gy-dy_-sy[t_,i])**2+(gx-dx_-sx[t_,i])**2)/(2*sig**2)).astype('f4')
        sn_,_=Z.stack(np.ascontiguousarray(Ps),np.ascontiguousarray(Ph),sx,sy,pad); k=sn_.shape[0]//2; v=np.where(dk,sn_[k-REG:k+REG+1,k-REG:k+REG+1],-99).max(); res.append(v)
    res=np.array(res); print('injected r',mag,'n',len(res),'median best S/N',np.median(res).round(1),'share with p<0.01',np.mean([(1+(off>=v).sum())/(1+len(off))<.01 for v in res]).round(2),flush=True)
