# chance links: S30 peaks (z>=6.5, passing, z<15) moved to random places, same speed, same rule. Two versions of the peak list.
import sys,json,numpy as np,time
sys.path[:0]=['/home/user/work/lead','/home/user/tess-moving-objects/tools/c']
import link;from from_peak import Small,convert;from search import geom
from multiprocessing import Pool
L='/home/user/work/lead/data/small/';R='/home/user/tess-moving-objects/results/part-c/'
n1,x,y,n2=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4];x0,x1,y0,y1,v0,v1=map(float,sys.argv[5:11]);N=int(sys.argv[11])
F1=Small(L+n1,'slow');h1=min(json.load(open(R+n1+'_slow.json'))['peaks']['fwd'],key=lambda h:np.hypot(h['x']-x,h['y']-y));a=convert(F1,h1);G=Small(L+n2,'slow')
P=json.load(open(R+n2+'_slow.json'))['peaks'];H=[(d,h) for d in('fwd','rev') for h in P[d] if h.get('good') and 6.5<=h['z']<15]
def one(j):
    i,px,py=j;d,h=H[i];T=geom.Tile(G.w,h['tx']+128,h['ty']+128,G.t,G.obs,G.tref);q=T.path(h['delta'],h['va'],h['vb'])+[px,py]
    try: return i,link.verdict(link.fit([a,convert(G,dict(h,x=px,y=py,ends=q[[0,-1]].tolist()))]))=='LINK'
    except Exception as e: return i,None
if __name__=='__main__':
    r=np.random.default_rng(3);J=[];nb=0
    # draw only inside the box, and weight by box area / CCD area
    w=(x1-x0)*(y1-y0)/2048**2
    for i,(d,h) in enumerate(H):
        v=np.hypot(h['vx'],h['vy'])
        if v0<v<v1: J+=[(i,*p) for p in np.c_[r.uniform(x0,x1,N),r.uniform(y0,y1,N)]]
    with Pool(1) as p: res=p.map(one,J)
    lk=np.zeros(len(H))
    for i,o in res: lk[i]+=bool(o)
    print('box share of the CCD',round(w,4),'errors',sum(o is None for _,o in res))
    for i,(d,h) in enumerate(H): print(d,round(h['x']),round(h['y']),round(h['z'],2),'speed',round(np.hypot(h['vx'],h['vy']),2),'linked in box',lk[i]/N,h.get('known') or '')
    e=lk/N*w;known=np.array([bool(h.get('known')) for d,h in H]);fw=np.array([d=='fwd' for d,_ in H])
    print('expected chance links in the field: all forward peaks',e[fw].sum().round(4),', forward without known objects',e[fw&~known].sum().round(4),', reversed',e[~fw].sum().round(4))
    v=np.array([v0<np.hypot(h['vx'],h['vy'])<v1 for d,h in H]);m=(lk[v]/N).mean() if v.any() else 0
    print('mean link share in box for peaks in the speed range',round(m,4))
