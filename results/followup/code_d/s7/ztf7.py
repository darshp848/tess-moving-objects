from check import *
from pathlib import Path
import requests; from concurrent.futures import ThreadPoolExecutor as _TP
f.ThreadPoolExecutor=lambda n:_TP(min(n,4))      # at most 4 requests at a time
fitf,lo,hi,tag=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]; o,s=pickle.load(open(D+fitf,'rb')); C=cloud(s[:400],lo-10,hi+10); lf=Path(D+f'ztf5_{tag}.json')
if not lf.exists(): L,bad=f.ztf_years(C,first=lo,last=hi); lf.write_text(json.dumps(L)); print('no answer for days',bad)
L=[q for q in json.loads(lf.read_text()) if lo<=q['day']<=hi]; print('listed',len(L),'deep enough',sum(q['maglim']>20.3 for q in L),flush=True)
Z=f.ztf_cutouts(C,L,D+f'ztf5_{tag}.npz',half=75,minlim=20.3); K=sorted((k[2:] for k in Z if k.startswith('m_')),key=lambda k:Z['m_'+k][0]); m=np.array([Z['m_'+k] for k in K]); psi=np.array([Z[k][0] for k in K]); phi=np.array([Z[k][1] for k in K]); w=np.array([np.median(b) for b in phi]); c=np.minimum(1,.15*w.sum()/w); print('used',len(K)); fl=np.array([k.split('_')[3] for k in K]); day=m[:,0]-m0
C=cloud(s[:60],lo-10,hi+10); E=[];N=[]
for t,ra,de in m: a,b=f.offsets(C.at(t,'ztf'),ra,de); E.append(a); N.append(b)
E,N=np.array(E),np.array(N); H=psi.shape[1]//2; I_=np.arange(len(K))[:,None]
def rd(M,x,y):
    ok=(abs(x)<H-1)&(abs(y)<H-1); x=np.clip(x+H,0,2*H-1.01); y=np.clip(y+H,0,2*H-1.01); a,b=x.astype(int),y.astype(int); u,v=x-a,y-b; return ((1-v)*((1-u)*M[I_,b,a]+u*M[I_,b,a+1])+v*((1-u)*M[I_,b+1,a]+u*M[I_,b+1,a+1]))*ok
def st(dx,dy,use=slice(None)):
    a=rd(psi,E+dx,N+dy)*c[:,None]; b=rd(phi,E+dx,N+dy)*c[:,None]; bb=rd(phi,E+dx,N+dy)*(c**2)[:,None]; a,b,bb=a[use],b[use],bb[use]; z=a.sum(0)/np.sqrt(np.maximum(bb.sum(0),1e-9)); return z,a,b
rng=np.random.default_rng(7); off=[]
while len(off)<200:
    r,a=rng.uniform(8,60),rng.uniform(0,2*np.pi); off.append((r*np.cos(a),r*np.sin(a)))
def test(name,use):
    u=np.zeros(len(K),bool); u[use]=True; ct=np.array([st(*q,u)[0].max() for q in off]); z,a,b=st(0,0,u); k=z.argmax(); mag=25-2.5*np.log10(max(a[:,k].sum()/b[:,k].sum(),1e-9)); print('%-22s images %d S/N %.2f (orbit of the fit %.2f), controls median %.2f, 99%% %.2f, highest %.2f, p %.4f, r-scale mag %.2f, 5 sigma depth %.2f'%(name,u.sum(),z[k],z[0],np.median(ct),np.percentile(ct,99),ct.max(),(1+(ct>=z[k]).sum())/401,mag,25-2.5*np.log10(5/np.sqrt((np.median(phi,(1,2))*c)[u].sum()))),flush=True); return k,a[:,k],b[:,k]
k,a,b=test('ALL',np.ones(len(K),bool))
if len(sys.argv)>5:
    for x,y in ((-300,0),(0,20),(20,200),(200,560),(560,930),(930,1300),(1300,1500)):
        u=(day>=x)&(day<y)
        if u.sum()>3: test(f'day {x} to {y}, {len(set(np.floor(day[u])))} nights',u)
    n_=np.floor(day); w_=np.zeros(len(K)); 
    for q in set(n_): w_[n_==q]=(n_==q).sum()
    test('nights with < 6 images',w_<6)
