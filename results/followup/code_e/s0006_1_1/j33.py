import sys,json,os,numpy as np
sys.path.insert(0,'/root/work/fu6c'); import joint as j,cloud as c,nbody
from search import known,orbit,geom,load
from types import SimpleNamespace
from astropy.io import fits
B=json.load(open('/home/user/tess-moving-objects/results/followup/predictions_s0006_661.json'))['boxes']
def stub(r,ccd):
    h=known.field(33,1,ccd); H=fits.Header(); [H.__setitem__(k,v) for k,v in h['header'].items() if v is not None]; m=dict(sector=33,cam=1,ccd=ccd,wcs=H.tostring(sep='\n')); F=SimpleNamespace(meta=m,w=load.get_wcs(m),tref=r['tref']); F.t=np.linspace(h['t0'],h['t1'],9); F.t+=r['tref']-F.t[4]; F.obs=geom.observer(np.array(F.t)); return F,h
def sky(F,h,sg=1,sh=(0,0)):
    T=geom.Tile(F.w,h['tx']+128,h['ty']+128,F.t,F.obs,F.tref); Q=sg*T.path(h['delta'],h['va'],h['vb'])+[h['x']+sh[0],h['y']+sh[1]]; s=F.w.all_pix2world(Q,0); return dict(btjd=F.t.tolist(),ra=s[:,0].tolist(),dec=s[:,1].tolist()),Q
def main(f,ccd,cand=None):
    r=json.load(open(f)); F,hd=stub(r,ccd); b=next(b for b in B if b['sector']==33 and b['ccd']==ccd); S,_=c.load('m1',n=20000); ob=known.tess(33); O=orbit.Orbits(S['bary'],S['jd'],S['jd'].min()-3,F.tref+2457005); P=[np.array(known.sky2pix(F.w,*known.unit2sky(O.seen(F.tref+a+2457000,ob(F.tref+a))[0]))) for a in(-2,0,2)]; X,Y=P[1]; V=(P[2]-P[0])/4; ok=np.isfinite(V).all(0)&(X>-100)&(X<2150)&(Y>-100)&(Y<2150); X,Y,V=X[ok],Y[ok],V[:,ok]
    poly=lambda x,y:np.stack([((x-1000)/1000)**a*((y-1000)/300)**k for a in range(5) for k in range(4) if a+k<5],-1); M=np.linalg.lstsq(poly(X,Y),V.T,rcond=None)[0]; sd=(V.T-poly(X,Y)@M).std(0); print('cloud on chip',ok.mean(),'speed as function of place: scatter',sd.round(3)); from scipy.spatial import cKDTree; T=cKDTree(np.c_[X/60,Y/20]); C=b['y_poly_in_x']
    box=lambda x,y:(b['x'][0]<x)&(x<b['x'][2])&(abs(y-np.polyval(C,x))<=b['tol_px'])
    def good(x,y,v): x,y=np.atleast_1d(x),np.atleast_1d(y); e=np.sqrt(sd**2+.05**2); d=(np.array(v)-poly(x,y)@M)/e; return box(x,y)&(T.query(np.c_[x/60,y/20])[0]<1)&((d**2).sum(1)<11.8)      # 3 sigma, 2 numbers
    rng=np.random.default_rng(4); U=rng.uniform(0,2047,(40000,2)); tot={}
    for s,g in(('fwd',1),('rev',-1)):
        H=[h for h in r['peaks'][s] if h['good'] and h['z']>=6.5 and not h.get('known')]; rows=[]; n1=n2=0
        for h in H:
            v=(g*h['vx'],g*h['vy']); vb=b['vx'][0]-.5<v[0]<b['vx'][2]+.5 and b['vy'][0]-.5<v[1]<b['vy'][2]+.5; me=cand and s=='fwd' and abs(h['x']-cand)<3; pa=box(U[:,0],U[:,1]).mean()*vb; pg=good(U[:,0],U[:,1],v).mean()*vb
            if not me: n1+=pa; n2+=pg
            if vb: rows.append((round(h['x']),round(h['y']),round(h['z'],2),np.round(v,2).tolist(),'in box' if box(h['x'],h['y']) else '','orbit ok' if good(h['x'],h['y'],v)[0] else '','p box %.3f p orbit %.3f'%(pa,pg)))
        print(s,len(H),'expected links from random places: box and speed %.3f, with the orbit test %.3f'%(n1,n2)); [print('   ',q) for q in rows]; tot[s]=(n1,n2)
    for h in r['peaks']['fwd']:
        if cand and abs(h['x']-cand)<3:
            t,Q=sky(F,h); print('path ends',Q[[0,-1]].round(1).tolist(),h['ends']); x=np.array([[h['x'],h['y']]]); print('speed expected there',(poly(x[:,0],x[:,1])@M).round(2),'nearest cloud',T.query(np.c_[x[:,0]/60,x[:,1]/20])[0]); u=np.array([known.sky2unit(a,e) for a,e in zip(t['ra'],t['dec'])]); bt=np.array(t['btjd']); n=u[4]/np.linalg.norm(u[4]); m=j.J('m1',[(bt-ob(bt)@n/orbit.C,u,ob)]); S2={'p':S['p'][np.random.default_rng(0).choice(len(S['p']),1500,replace=False)]}; q,a=m.best(S2,n=4); j.show(q,m,'two sectors %s'%a); import pickle; pickle.dump({k:q[k] for k in('p','C','chi','el')},open('/root/work/fu6c/two%d.pkl'%ccd,'wb')); json.dump(t,open('/root/work/fu6c/t%d.json'%ccd,'w'))
main(sys.argv[1],int(sys.argv[2]),float(sys.argv[3]) if len(sys.argv)>3 else None)
