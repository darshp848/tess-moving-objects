"""linkx.py NAME MODE X Y REMOTE.json : link one of my peaks with all saved peaks (z>=6.5) of a field run elsewhere; chance from random places."""
import sys,json,numpy as np
sys.path[:0]=['/home/user/work/lead','/home/user/tess-moving-objects/tools/c']
import link;from from_peak import Small,convert;from search import known,geom,cuts
n,m,x,y,f=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),sys.argv[5];NR=int(sys.argv[6]) if len(sys.argv)>6 else 0
F=Small('/home/user/work/lead/data/small/'+n,m);r=json.load(open('/home/user/tess-moving-objects/results/part-c/'+n+('' if m=='fast' else '_slow')+'.json'))
h=min(r['peaks']['fwd'],key=lambda h:np.hypot(h['x']-x,h['y']-y));a=convert(F,h)
R=json.load(open(f));s,c,d=R['sector'],R['cam'],R['ccd'];fd=known.field(s,c,d)
class Z: pass
def field(e0,e1):
    G=Z();G.w=known.wcs_of(fd);G.meta=dict(sector=s,cam=c,ccd=d);G.tref=R['tref'];G.t=np.linspace(R['tref']-e0,R['tref']+e1,60);G.obs=geom.observer(np.linspace(fd['t0'],fd['t1'],50));return G
# half length of the time base from the saved path ends
half=(fd['t1']-fd['t0'])/2;best=None
H=[q for k in('fwd','rev') for q in R['peaks'][k]];q0=[q for q in R['peaks']['fwd'] if q['z']>6.5][:12]
for e in np.arange(half-.6,half+.3,.01):
    G=field(e,e);er=np.mean([np.abs((geom.Tile(G.w,q['tx']+128,q['ty']+128,G.t[[0,-1]],G.obs,G.tref).path(q['delta'],q['va'],q['vb'])+[q['x'],q['y']])-np.array(q['ends'])).max() for q in q0[:4]])
    if best is None or er<best[0]: best=(er,e)
G=field(best[1],best[1]);print('path ends agree to',round(best[0],2),'px, half length',round(best[1],2),'d; my track',a['id'],a['z'])
rng=np.random.default_rng(2);tot={'fwd':0,'rev':0}
for k in('fwd','rev'):
    for q in R['peaks'][k]:
        if q['z']<6.5 or not cuts.good(q,mode=m): continue
        T=geom.Tile(G.w,q['tx']+128,q['ty']+128,G.t,G.obs,G.tref);Q=T.path(q['delta'],q['va'],q['vb'])
        def tr(X,Y): return convert(G,dict(q,x=X,y=Y,ends=(Q[[0,-1]]+[X,Y]).tolist()))
        if k=='fwd':
            u=link.fit([a,tr(q['x'],q['y'])]);v=link.verdict(u)
            if v=='LINK' or (u and u['chi2']<60): print(k,f"x {q['x']:.1f} y {q['y']:.1f} v {q['vx']:.2f} {q['vy']:.2f} z {q['z']:.2f}",v,{z:round(u[z],3) for z in('chi2','dof','prob','r','sigma_r','a','e','i')},q.get('known'))
        for i in range(NR):
            X,Y=rng.uniform(0,2048,2);tot[k]+=(link.verdict(link.fit([a,tr(X,Y)]))=='LINK')/NR
if NR: print('expected chance links in this field: forward list',tot['fwd'],'reversed list',tot['rev'],'trials per peak',NR)
