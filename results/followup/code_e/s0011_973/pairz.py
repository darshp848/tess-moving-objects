from link12 import *; import cloud as cl; from pix import cut,snmap
Zd=pickle.load(open(D+'det_z2.pkl','rb')); ZP=26.045
def trail(d): return np.array([((abs(d['y']-y)<=2)&(abs(d['x']-x)<80)).sum() for x,y in zip(d['x'],d['y'])])
def zs(im):
    o=[]
    for (i,cc),d in Zd.items():
        if i!=im: continue
        q=(d['near']>1)&(d['sn']>5)&(d['sharp']<1.35)&(d['wide']<1.4)&(d['wide']>.75)&(d['mask']<.15)&(trail(d)<4); m=ZP-2.5*np.log10(d['flux']); q&=(m>19.2)&(m<22); o.append(np.c_[d['ra'],d['dec'],d['sn'],m,d['sharp'],d['wide'],d['near']][q])
    return np.concatenate(o)
def gi(L,lo,hi,smin):
    o=[]
    for d in L: q=(d['near']>1)&(d['sn']>smin)&(d['sharp']<1.35)&(d['wide']<1.4)&(d['wide']>.75)&(d['mask']<.15)&(trail(d)<4)&(d['mag']>lo)&(d['mag']<hi); o.append(np.c_[d['ra'],d['dec'],d['sn'],d['mag'],d['sharp'],d['wide'],d['near']][q])
    return np.concatenate(o)
if __name__=='__main__':
    Z1,Z2=zs(IM[2][0]),zs(IM[3][0]); A={0:gi(g,20.2,22.9,5),1:gi(i,19.4,22.2,5),2:Z1,3:Z2}
    t=cKDTree(np.c_[Z2[:,0]*.88,Z2[:,1]]); h,j=t.query(np.c_[Z1[:,0]*.88,Z1[:,1]]); print({n:(len(a),len(inel(a,n)[0])) for n,a in A.items()},'(all, in ellipse); z seen in both exposures',(h*3600<1).sum())
    both=Z1[h*3600<1]; e=inel(both,2); print('z in both and in ellipse',len(e[0])); [print('   RA %.5f Dec %.5f S/N %.1f mag %.2f sh %.2f wd %.2f near %.1f'%tuple(x)) for x in e[0]]
    star=lambda a:(a[:,4]>.8)&(a[:,4]<1.17)
    for x,y in ((0,1),(0,2),(0,3),(1,2),(1,3)):
        a,b=A[x][star(A[x])],A[y][star(A[y])]; na,nb,o=pairs(a,b,x,y); print('pairs',IM[x][0],IM[y][0],'star-like in ellipse',na,nb,'fit one orbit',len(o)); show(o,10)
        if y>=2:   # the other z exposure must agree where it is covered and unmasked
            for q in o[:40]:
                other=Z2 if y==2 else Z1; dd=np.hypot((other[:,0]-q[2][0])*.88,other[:,1]-q[2][1]).min()*3600
                if dd<1.2: print('     CONFIRMED in the other z exposure: chi2 %.1f'%q[0],q[1][:4],q[2][:4],q[3])
