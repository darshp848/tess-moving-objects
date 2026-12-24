import sys,json,numpy as np
sys.path[:0]=['/home/user/work/lead','/home/user/tess-moving-objects/tools/c']
import link;from from_peak import Small,convert;from search import geom
L='/home/user/work/lead/data/small/';R=json.load(open('/home/user/tess-moving-objects/results/followup/s0063_1_2_search.json'))
F1=Small(L+'s0036_1_4','fast');h1=min(json.load(open('/home/user/tess-moving-objects/results/part-c/s0036_1_4.json'))['peaks']['fwd'],key=lambda h:np.hypot(h['x']-792.1,h['y']-791.9));a=convert(F1,h1);G=Small(L+'s0063_1_2','fast')
b=R['box'];ib=lambda x,y,v:b[0]<x<b[1] and b[2]<y<b[3] and b[4]<v<b[5]
rng=np.random.default_rng(0);N=int(sys.argv[1]);tot={'fwd':0,'rev':0};n={'fwd':0,'rev':0}
for k in('fwd','rev'):
    for h in R['peaks'][k]:
        v=np.hypot(h['vx'],h['vy']);T=geom.Tile(G.w,h['tx']+128,h['ty']+128,G.t,G.obs,G.tref);Q=T.path(h['delta'],h['va'],h['vb'])
        tr=lambda X,Y:convert(G,dict(h,x=X,y=Y,ends=(Q[[0,-1]]+[X,Y]).tolist()))
        if k=='fwd' and h['z']>=6.5:
            f=link.fit([a,tr(h['x'],h['y'])]);vd=link.verdict(f);w=ib(h['x'],h['y'],v)
            if w or vd=='LINK' or h['z']>7.5: print(f"x {h['x']:.1f} y {h['y']:.1f} v {h['vx']:.2f} {h['vy']:.2f} z {h['z']:.2f} box {w} {vd}",{q:round(f[q],3) for q in('chi2','prob','r','a','e','i')} if f else '',h['seg'],'d',round(h['d']))
        if b[4]<v<b[5]:
            n[k]+=1
            for _ in range(N): tot[k]+=(link.verdict(link.fit([a,tr(rng.uniform(b[0],b[1]),rng.uniform(b[2],b[3]))]))=='LINK')/N*(b[1]-b[0])*(b[3]-b[2])/2048**2
print('peaks in the speed range',n,'expected chance links in the box',tot)
