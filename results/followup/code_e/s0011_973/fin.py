"""Last pass of rule 1: every uncatalogued star-like source in the ellipse of each image, checked in pixels of other nights (i, z and r/g)."""
import pairz as Pz; from pairz import *; import pix; pix.D=D+'img/'; from concurrent.futures import ThreadPoolExecutor
def tr2(d): return np.array([((abs(d['y']-y)<=3)&(abs(d['x']-x)<400)&(d['near']>1)).sum() for x,y in zip(d['x'],d['y'])])
def other(q,im,mx=5):
    L=pix.lst(q[0],q[1]); o=[]; pr=sorted((a for a in L.items() if a[0][4:10]!=im[4:10]),key=lambda a:'izrg'.find(a[1][2]))
    for n,(y,cc,b) in pr:
        if len(o)>=mx: break
        try:
            r=pix.cut(y,cc,q[0],q[1])
            if r is None: continue
            s,x,yy,*_=r; G,bad=pix.snmap(s); iy,ix=np.indices(s.shape); m=np.hypot(ix-x,iy-yy)*.262<.6
            if m.sum()<5 or bad[m].any(): continue
            o.append((n[4:10],b,round(float(G[m].max()),1)))
        except Exception: pass
    return o
def lim(L,n,lo,hi):
    o=[]
    for d in L:
        m=ZP-2.5*np.log10(d['flux']) if n>=2 else d['mag']; q=(d['near']>1)&(d['sharp']>.82)&(d['sharp']<1.17)&(d['wide']>.85)&(d['wide']<1.2)&(d['mask']<.1)&(m>lo)&(m<hi); q[q]&=(tr2(d)[q]<8); o.append(np.c_[d['ra'],d['dec'],d['sn'],m,d['sharp'],d['wide'],d['near']][q])
    return np.concatenate(o)
zl=lambda im:[d for (a,b),d in Zd.items() if a==im]; res={}
if __name__=='__main__':
    for n,L,lo,hi in ((0,g,20.3,22.7),(1,i,19.4,21.9),(2,zl(IM[2][0]),19.3,21.7),(3,zl(IM[3][0]),19.3,21.7)):
        q=inel(lim(L,n,lo,hi),n)[0]; print(IM[n][0],IM[n][2],'candidates to check',len(q),flush=True)
        if len(q)>70: q=q[np.argsort(-q[:,2])][:70]; print('  only the 70 brightest checked')
        keep=[]
        with ThreadPoolExecutor(2) as ex: O=list(ex.map(lambda x:other(x,IM[n][0]),q))
        for x,o in zip(q,O):
            if len(o)>=2 and max(v[2] for v in o)<4.5: keep.append(x); print('   MOVING? RA %.5f Dec %.5f S/N %.1f mag %.2f sh %.2f wd %.2f near %.1f'%tuple(x),o,flush=True)
            elif len(o)<2: keep.append(x); print('   not enough other images: RA %.5f Dec %.5f S/N %.1f mag %.2f'%tuple(x[:4]),o)
        res[n]=np.array(keep).reshape(-1,7)
    np.save(D+'fin.npy',res,allow_pickle=True)
    for x,y in ((0,1),(0,2),(0,3),(1,2),(1,3)):
        if len(res[x]) and len(res[y]): na,nb,o=pairs(res[x],res[y],x,y); print('pairs',IM[x][0],IM[y][0],na,nb,'fit one orbit',len(o)); show(o,12)
