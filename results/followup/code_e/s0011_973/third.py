"""Third-night test: every pair of nights that fits one orbit must show the source in the other images at the predicted place."""
from fin import lim,zl; from pairz import *; import follow_pair as FP, pix; pix.D=D+'img/'; from scipy.ndimage import gaussian_filter
l.ALL={'X':('s0011_1_4',973.4,11)}
import det2
MAPS={}
for n,yy,ccs in ((0,'ls-dr11',['decam-823604-S26','decam-823604-S29','decam-823604-S30']),(1,'ls-dr10',['decam-828232-N31','decam-828232-N27','decam-828232-N28']),(2,'ls-dr11',['decam-873501-N5','decam-873501-N6']),(3,'ls-dr11',['decam-873502-S21','decam-873502-S25','decam-873502-S22','decam-873502-S26'])):
    for cc in ccs:
        A_,w,_=pix.ccd(yy,cc); a,bad=det2.prep(A_); G=gaussian_filter(a,2.35 if n==0 else 1.42).astype('f4'); s=1.48*np.median(abs(G[::9,::9])); MAPS.setdefault(n,[]).append((G/s,bad,w))
def sn(n,ra,de,r):
    for G,bad,w in MAPS[n]:
        x,y=map(float,w.all_world2pix(ra,de,0,quiet=True)); R=r/.262
        if 25<x<G.shape[1]-25 and 25<y<G.shape[0]-25:
            y0,x0=int(y-R),int(x-R); y0,x0=max(y0,0),max(x0,0); b=G[y0:int(y+R)+2,x0:int(x+R)+2]; iy,ix=np.indices(b.shape); m=np.hypot(ix+x0-x,iy+y0-y)<=R; return float(b[m].max())
    return np.nan
gg=lim(g,0,20.3,22.7); ii=lim(i,1,19.4,21.9); z1=lim(zl(IM[2][0]),2,19.3,21.7); z2=lim(zl(IM[3][0]),3,19.3,21.7); T={0:gg,1:ii,2:z1,3:z2}; tot=0; ps=0
for x,y in ((0,1),(0,2),(0,3),(1,2),(1,3)):
    na,nb,o=pairs(T[x],T[y],x,y); n3=0; nf=0
    for q in o:
        obs=[(IM[x][1],*q[1][:2]),(IM[y][1],*q[2][:2])]; p0,ch,el,g_,C,r=FP.fitset('X',obs,q[4][None]); PP,_=FP.places('X',g_,p0,C,[m[1] for m in IM],n=200); v={}
        for n in range(4):
            if n in (x,y): continue
            a,d=PP[n]; e=max(1.,2.5*np.hypot(a.std()*3100,d.std()*3600)); v[n]=(round(sn(n,a[0],d[0],e),1),round(e,1))
        s=[u[0] for u in v.values()]; seen=sum(u>=5 for u in s if u==u); empty=sum(u<5 for u in s if u==u); nf+=1
        if empty==0 and seen: n3+=1; print('   SHOWS chi2 %.1f'%q[0],q[1][:4].round(5),q[2][:4].round(5),v,q[3],flush=True)
        if empty==0 and not seen: print('   no other coverage',q[1][:4].round(5),q[2][:4].round(5),'chi2 %.1f'%q[0])
    print('pair',IM[x][2],IM[y][0],IM[y][2],'sources',na,nb,'fits',nf,'with no empty place in the other images',n3,flush=True)
