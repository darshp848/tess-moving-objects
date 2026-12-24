import sys,json,numpy as np; sys.path[:0]=['.','tools/c']
import link; from from_peak import Small,convert; from search import geom
S=sys.argv[1]+'/lead/'; R='/home/user/tess-moving-objects/results/part-b/'
def field(n):
    import os; d=S+'data/small/'+n; d=d if os.path.exists(d+'/meta.json') else S+'data/'+n
    return Small(d,'slow'),json.load(open(R+n+'_slow.json'))['peaks']
F1,P1=field('s0002_1_1'); F2,P2=field('s0029_1_1'); good=lambda L,z:[h for h in L if h['good'] and h['z']>=z]
A={1:min(P1['fwd'],key=lambda h:abs(h['x']-430)),2:min(P1['fwd'],key=lambda h:abs(h['x']-582.6))}
box={1:(14,746,952,1003,4.0,4.5),2:(18,1049,595,665,4.5,5.2)}
def show(a,b):
    r=link.fit([a,b]); return link.verdict(r),r
for i,h in A.items():
    a=convert(F1,h)
    for g in good(P2['fwd'],6.5):
        b=convert(F2,g); v,r=show(a,b); x0,x1,y0,y1,v0,v1=box[i]; sp=np.hypot(g['vx'],g['vy']); inb=x0-15<g['x']<x1+15 and y0-15<g['y']<y1+15 and v0-.5<sp<v1+.5
        if v=='LINK' or inb: print('peak',i,'with',round(g['x'],1),round(g['y'],1),'z',round(g['z'],2),'speed',round(sp,2),'in box',inb,v,{k:(round(float(x),4) if np.isscalar(x) and not isinstance(x,str) else None) for k,x in r.items() if np.isscalar(x) and not isinstance(x,(str,bool))})
# chance: every S29 peak (forward, and reversed turned round) at random places on the CCD
rng=np.random.default_rng(3); H=[(1,h) for h in good(P2['fwd'],6.5)]+[(-1,h) for h in good(P2['rev'],6.5)]; N=2500
for i,h in A.items():
    a=convert(F1,h); x0,x1,y0,y1,v0,v1=box[i]; nb=nl=0; tot=N*len(H)
    for k in range(tot):
        s,g=H[k%len(H)]; px,py=rng.uniform(0,2048,2)
        if not(x0-15<px<x1+15 and y0-15<py<y1+15): continue
        if not v0-.5<np.hypot(g['vx'],g['vy'])<v1+.5: continue
        nb+=1; T=geom.Tile(F2.w,g['tx']+128,g['ty']+128,F2.t,F2.obs,F2.tref); q=T.path(g['delta'],g['va'],g['vb'])+[px,py]
        try: b=convert(F2,dict(g,x=px,y=py,ends=q[[0,-1]].tolist()))
        except Exception: continue
        nl+=link.verdict(link.fit([a,b]))=='LINK'
    n=len(good(P2['fwd'],6.5)); print('chance, peak',i,': in box and speed',nb,'linked',nl,'of',tot,'-> expected in box',round(nb/tot*n,4),'expected links',round(nl/tot*n,4))
