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
REG=10; INN=170; lim=max(np.abs(np.r_[r['E'],r['N']]).max() for r in z) if z else 0; pad=int(lim)+2; half=INN+pad; print('pad',pad)
def one(r):
    try: return Z.load(r,r['ra'],r['dec'],half)
    except Exception as e: return f'{type(e).__name__}: {e}'[:80]
t0=time.time()
with cf.ThreadPoolExecutor(6) as ex: L=list(ex.map(one,z))
ok=[i for i,q in enumerate(L) if not isinstance(q,str)]; print('loaded',len(ok),'failed',Counter(q for q in L if isinstance(q,str)).most_common(4),round(time.time()-t0),'s',flush=True)
psi,phi=(np.array([L[i][k] for i in ok]) for k in (0,1)); f0=np.array([np.median((p_/np.maximum(q_,1e-12))[q_>0]) for p_,q_ in zip(psi,phi)]); print('zero level, S/N units per image: median',np.median(f0*np.sqrt(np.median(phi,axis=(1,2)))).round(3),'range',(f0*np.sqrt(np.median(phi,axis=(1,2)))).min().round(2),(f0*np.sqrt(np.median(phi,axis=(1,2)))).max().round(2)); psi=(psi-f0[:,None,None].astype('f4')*phi); s1=psi/np.sqrt(np.maximum(phi,1e-12)); nm=1.4826*np.median(abs(s1),axis=(1,2)); nm[nm==0]=1; phi/=(nm**2)[:,None,None]; psi/=(nm**2)[:,None,None]; s1/=nm[:,None,None]; del L; ph0=np.median(phi,axis=(1,2)); print('phi median, S/N of 1 unit: share of total weight in top 5 images',(np.sort(ph0)[::-1][:5]/ph0.sum()).round(2),'nm range',nm.min().round(2),np.median(nm).round(2),nm.max().round(2)); print('per-image map: 99.9 pct',np.percentile(np.percentile(s1,99.9,axis=(1,2)),[5,50,95]).round(2)); m=abs(s1)>8; psi[m]=0; phi[m]=0
sx=np.array([1.5*np.rint(z[i]['E']/1.5) for i in ok]).T.astype(np.int64); sy=np.array([1.5*np.rint(z[i]['N']/1.5) for i in ok]).T.astype(np.int64); U=np.unique(np.c_[sx,sy],axis=0); n=len(ok); sx,sy=np.ascontiguousarray(U[:,:n]),np.ascontiguousarray(U[:,n:]); print('distinct tracks',len(U),flush=True)
T0_=len(U)//2; q0=[np.mean([psi[f,pad+INN+sy[T0_,f]+a_,pad+INN+sx[T0_,f]+b2] for f in range(n)])/1 for a_,b2 in ((0,0),)]; R_=np.random.default_rng(0); v=[]
for _ in range(3000):
    a_,b2=R_.integers(-INN,INN,2); t_=R_.integers(len(U)); f=np.arange(n); y_=pad+INN+a_+sy[t_]; x_=pad+INN+b2+sx[t_]; v.append(psi[f,y_,x_].sum()/np.sqrt(max(phi[f,y_,x_].sum(),1e-9)))
print('single random tracks: mean',np.mean(v).round(2),'sd',np.std(v).round(2),'max',np.max(v).round(2),flush=True)
sn,bt=Z.stack(psi,phi,sx,sy,pad); c=sn.shape[0]//2; yy,xx=np.mgrid[-REG:REG+1,-REG:REG+1]; dk=xx**2+yy**2<=REG**2; out=[]
for j in range(-(INN//(2*REG))+1,INN//(2*REG)):
    for i in range(-(INN//(2*REG))+1,INN//(2*REG)):
        y,x=c+2*REG*j,c+2*REG*i; q=np.where(dk,sn[y-REG:y+REG+1,x-REG:x+REG+1],-99); k=np.unravel_index(q.argmax(),q.shape); out.append((i==0 and j==0,float(q[k]),i*2*REG+k[1]-REG,j*2*REG+k[0]-REG,y-REG+k[0],x-REG+k[1]))
on=next(o for o in out if o[0]); off=np.array([o[1] for o in out if not o[0]]); T=bt[on[4],on[5]]; f=np.arange(n); yy=on[4]+pad+sy[T]; xx=on[5]+pad+sx[T]; a,b_=psi[f,yy,xx],phi[f,yy,xx]
print('ON S/N',round(on[1],2),'offset arcsec E,N',on[2],on[3],'mag',round(25-2.5*np.log10(max(a.sum()/b_.sum(),1e-9)),2),'5 sigma limit',round(25-2.5*np.log10(5/np.sqrt(b_.sum())),2),'OFF regions',len(off),'max',off.max().round(2),'median',np.median(off).round(2),'p',(1+(off>=on[1]).sum())/(1+len(off)))
g=b_>0; e=a[g]/np.sqrt(b_[g]); print('images used',g.sum(),'single-image S/N',np.sort(e)[::-1][:8].round(1),'halves',[(a[q].sum()/np.sqrt(b_[q].sum())).round(2) for q in (f%2==0,f%2==1,f<n//2,f>=n//2)])

c_=out; o2=np.array(sorted([o[1] for o in c_ if not o[0]])[::-1][:8]); print('top off',o2.round(2)); print('sd of the final map',np.std(sn).round(2),np.median(sn).round(2))
B=P; dt=[z[i]['mjd']-mj0 for i in ok]; print('best track id',T,'E,N at first,mid,last',[(int(sx[T,q]),int(sy[T,q])) for q in (0,n//2,n-1)])
el_=_q['el']; near=np.where((np.abs(np.array([np.rint(z[i]['E']/1.5)*1.5 for i in ok]).T-sx[T]).max(1)<2)&(np.abs(np.array([np.rint(z[i]['N']/1.5)*1.5 for i in ok]).T-sy[T]).max(1)<2))[0]; print('orbits on the best track',len(near),{k:np.round(v[near][:4],2).tolist() for k,v in el_.items()})
fl=[z[i]['filt'] for i in ok]; 
for F in ('zg','zr','zi'): q=np.array([x==F for x in fl]); print(F,q.sum(),(a[q].sum()/np.sqrt(b_[q].sum())).round(2),'mag',round(25-2.5*np.log10(max(a[q].sum()/b_[q].sum(),1e-9)),2))
d_=np.array(dt)
for lo,hi in ((-46,-30),(-30,-20),(-20,0),(0,10),(10,20),(20,46)): q=(d_>=lo)&(d_<hi); print('days',lo,hi,q.sum(),(a[q].sum()/np.sqrt(max(b_[q].sum(),1e-9))).round(2))
import pickle as pk; pk.dump(dict(on=on,T=T,near=near,q=_k,near_k=_k[near]),open(S+f'/{w}_zbest.pkl','wb'))
