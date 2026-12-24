"""Predicted places in Sectors 61, 88, 34 (no image is loaded): box, a narrow band y(x), and speed as a function of x."""
import sys,json,pickle,numpy as np
sys.path[:0]=['/home/user/fu']
from search import orbit,known
D='/home/user/data/fu/s0007_1_3_slow_1666_1976/'; h,S=pickle.load(open(D+'orbit.pkl','rb')); r=np.random.default_rng(5); k=r.choice(len(S['chain']),6000,replace=False); Q=orbit.pack(S['frame'],S['chain'][k],S['chain_z'][k]); T=known.mids(); out={}
O=orbit.Orbits(Q['bary'],Q['jd'],T[7]-10,T[88]+20,h=4.); i=Q['el']['i']; e=Q['el']['e']
o7=known.tess(7); _,d7,r7=O.seen(T[7],np.asarray(o7(T[7]-2457000)).ravel())
for s,c in ((34,(1,4)),(61,(1,4)),(88,(1,4)),(88,(1,3))):
    H=orbit.headers(s,(c[0],),(c[1],)); q=H[c]; w=known.wcs_of(q); ob=known.tess(s); tm=(q['t0']+q['t1'])/2
    g=lambda t:known.sky2pix(w,*known.unit2sky(O.seen(t+2457000,np.asarray(ob(t)).ravel())[0])); x,y=g(tm); X,Y=g(tm+1); X0,Y0=g(tm-1); _,d,rr=O.seen(tm+2457000,np.asarray(ob(tm)).ravel()); vx,vy=(X-X0)/2,(Y-Y0)/2; on=(x>0)&(x<2047)&(y>0)&(y<2047); dm=5*np.log10(d*rr/(d7*r7))
    P=np.polyfit(x[on]/1000,y[on],3); res=y-np.polyval(P,x/1000); pv=np.polyfit(x[on]/1000,vx[on],2); rv=vx-np.polyval(pv,x/1000); pc=lambda v:np.percentile(v[on],[2.5,50,97.5]).round(2).tolist()
    print(f'S{s} {c} tref {tm:.2f} share {on.mean():.2f}, of i<90 {on[i<90].mean():.2f}, of i>90 {on[i>90].mean():.2f}, of i<90 & e<0.6 {on[(i<90)&(e<.6)].mean():.2f}'); print('  x',pc(x),'y',pc(y),'vx',pc(vx),'vy',pc(vy),'mag change',pc(dm)); print('  y(x) poly x/1000',P.round(2).tolist(),'residual',pc(res),'vx(x) poly',pv.round(3).tolist(),'residual',pc(rv))
    for nm,m in (('i<90,e<0.6',(i<90)&(e<.6)&on),('i<90',(i<90)&on),('i>90',(i>90)&on)):
        if m.sum()>20: print('   ',nm,int(m.sum()),'x',np.percentile(x[m],[2.5,50,97.5]).round(0),'res y',np.percentile(res[m],[2.5,50,97.5]).round(1),'vx',np.percentile(vx[m],[2.5,97.5]).round(2))
