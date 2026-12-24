"""Second search of the ecliptic band with session B's linker. usage: band.py split REDDIR TMP | band.py run TMP S OUT.jsonl STOP_HHMM [workers]"""
import sys,os,glob,json,time,pickle,numpy as np
os.environ.setdefault('NUMBA_NUM_THREADS','1')
import multiprocessing as mp
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from scan import ecl
from controls import shifted
CT=int(os.environ.get('CONTROL',0))
LB=(-22,-10,2,14)
def part(a):
    k,F,T=a;P=[]
    for f in F:
        z=np.load(f);l,b=ecl(z['ra'].astype(float),z['dec'].astype(float));m=(b>=-22)&(b<26);P.append([z[c][m] for c in('tid','ra','dec','g')]+[(np.floor((b[m]+22)/12)*18+np.floor(l[m]/20)).astype(np.int8)])
    t,r,d,g,x=map(np.concatenate,zip(*P));o=np.argsort(x,kind='stable');c=np.searchsorted(x[o],np.arange(73))
    for i in range(72): q=o[c[i]:c[i+1]];np.savez(f'{T}/{i:02d}_{k:02d}.npz',tid=t[q],ra=r[q],dec=d[q],g=g[q])
    return len(t)
def box(a):
    i,T,S,stop=a
    if int(time.strftime('%H%M',time.gmtime()))>=stop: return dict(box=i,skipped=True)
    import tracklets,link;from both import ok,merge;from kcat import Known;from moons import Moons;import pyarrow.parquet as pq;from scipy.interpolate import CubicSpline
    t0=time.time();L=[np.load(f) for f in sorted(glob.glob(f'{T}/{i:02d}_*.npz'))];D={c:np.concatenate([z[c] for z in L]) for c in('tid','ra','dec','g')};n0=len(D['tid']);G=21-D['g']/64;tab=np.load(T+'/time.npz');sp=CubicSpline(tab['vt'],tab['v'])
    for gm in (21,20.6,20.3,20,19.5,19,18.5):
        m=G<=gm
        if m.sum()>4.5e6: continue
        d={c:v[m] for c,v in D.items()};o=np.argsort(d['tid']);d={c:v[o] for c,v in d.items()};d['ra']=d['ra'].astype(float);d['dec']=d['dec'].astype(float)
        if np.ptp(d['ra'])>300: d['ra']=(d['ra']+180)%360-180
        jd=np.interp((d['tid']>>17)*204800,tab['x'],tab['y'])+2455197.5;jd-=1.550519768e-8*(jd-2443144.5);d['jd']=jd;d['obs']=sp(jd)
        if CT: d=shifted(d,CT)          # control sky: 2-day blocks moved, Gaia's orbit mirrored
        try: I,J=tracklets.build(d,CT>0,cap=60000)
        except AssertionError: continue
        if len(I)<=250000: break
    r=dict(box=i,lon=int(i%18*20),lat=LB[i//18],rows=n0,G=gm,pairs=len(I),known=[],moons=[],accepted=0,un4=0,count=[])
    if len(I)>250000: r['too_dense']=True;return r
    F=merge(link.link(d,I,J,np.load(S+'/dl/planets.npz'),CT>0,verbose=False)) if len(I) else [];K=_K[0];U,R=tracklets.frame(d,CT>0)
    for f in F:
        if not ok(f): continue
        r['accepted']+=1;k=f[7][np.linspace(0,len(f[7])-1,min(5,len(f[7]))).astype(int)];n,off,_=K.match(jd[k],U[k],R[k]);g=round(float(21-np.median(d['g'][f[7]])/64),2)
        if off<10: r['known'].append((str(n),round(float(f[3]),1),int(f[1]),int(f[0]),g));continue
        n,off=_K[1].match(jd[k],U[k],R[k])
        if off<3: r['moons'].append((n,int(f[1]),int(f[0]),g));continue
        r['un4']+=1
        if f[1]>=5 and f[0]>=8 and f[2]<1.8: r['count'].append(dict(visits=int(f[1]),n=int(f[0]),chi=round(float(f[2]),2),r=round(float(f[3]),2),tid=[int(x) for x in d['tid'][f[7]]]))
    r['s']=round(time.time()-t0);return r
_K=[]
def init(S):
    from kcat import Known;from moons import Moons;_K.extend([Known(S+'/dl/kcat.npz'),Moons(S+'/dl/moons.npz')])
if __name__=='__main__':
    if sys.argv[1]=='split':
        F=sorted(glob.glob(sys.argv[2]+'/rev?????.npz'));T=sys.argv[3];os.makedirs(T,exist_ok=True)
        with mp.get_context('spawn').Pool(4) as p: print(sum(p.imap(part,[(k,F[k*50:k*50+50],T) for k in range((len(F)+49)//50)])))
    else:
        T,S,O,stop=sys.argv[2],sys.argv[3],sys.argv[4],int(sys.argv[5]);import pyarrow.parquet as pq
        X=[];Y=[]
        for f in sorted(glob.glob(S+'/sl/rev*.parquet')): q=pq.read_table(f,columns=['obmt_time','jd_time']);X.append(q[0].to_numpy()[::30]);Y.append(q[1].to_numpy()[::30])
        v=open(S+'/dl/gaia_vec.txt').read();v=v[v.index('$$SOE')+6:v.index('$$EOE')].strip().split('\n');V=np.array([[float(l.split(',')[i]) for i in(0,2,3,4)] for l in v]);np.savez(T+'/time.npz',x=np.concatenate(X),y=np.concatenate(Y),vt=V[:,0],v=V[:,1:])
        with mp.get_context('spawn').Pool(int(sys.argv[6]) if len(sys.argv)>6 else 3,initializer=init,initargs=(S,),maxtasksperchild=12) as p, open(O,'w') as o:
            for r in p.imap_unordered(box,[(i,T,S,stop) for i in range(72)]): o.write(json.dumps(r,default=float)+'\n');o.flush()
        print('finished')
