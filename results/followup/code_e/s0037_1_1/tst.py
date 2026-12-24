from gc_ import *; from maps import *; import det2
def test(f,k,b,mj,ref=None):
    (ra,de,V,w),=pred(f,[mj],.3); cd=np.cos(np.radians(de)); iv=np.linalg.inv(V); L=pix.lst(ra,de); v=L.get(k); print('==',k,b,'place RA %.5f Dec %.5f 1 sigma %.1f x %.1f'%(ra,de,w[1],w[0]),v,flush=True)
    if not v: return []
    r=smap(v,ra,de,k[4:10],k); Z=np.nan_to_num(r[0]); ch=iv[0,0]*E*E+2*iv[0,1]*E*N+iv[1,1]*N*N; ins=ch<5.99; d=det2.detect(v[0],v[1]); pk=(Z==maximum_filter(Z,7))&(Z>=4.); P=[]
    for i,j in zip(*np.where(pk)):
        a_,b_=ra+E[i,j]/3600/cd,de+N[i,j]/3600; h=np.hypot((d['ra']-a_)*cd,d['dec']-b_)*3600; n=h.argmin(); P.append((float(E[i,j]),float(N[i,j]),float(Z[i,j]),float(ch[i,j]),float(a_),float(b_),(round(float(h[n]),1),round(float(d['sn'][n]),1),round(float(d['sharp'][n]),2),round(float(d['wide'][n]),2)),float(d['ra'][n]),float(d['dec'][n])))
    star=[p for p in P if p[2]>=5 and p[6][0]<.9 and .72<p[6][2]<1.28 and .72<p[6][3]<1.35]; ok=lambda p,o=(0,0):np.array([p[0]-o[0],p[1]-o[1]])@iv@np.array([p[0]-o[0],p[1]-o[1]])<5.99
    g=np.random.default_rng(1); c_=0; t=0
    while t<50:
        o=(g.uniform(-150,150),g.uniform(-250,250))
        if o@iv@np.array(o)<25: continue
        t+=1; c_+=any(ok(p,o) for p in star)
    print('   usable in region %.2f, all peaks inside %s'%(np.isfinite(r[0][ins]).mean(),[(round(p[2],1),round(p[0],1),round(p[1],1),p[6]) for p in P if ok(p)])); I=[p for p in star if ok(p)]; print('   STAR-LIKE S/N>=5 inside:',[('RA %.5f Dec %.5f'%(p[7],p[8]),'S/N %.1f raw %.1f'%(p[2],p[6][1]),'E %.1f N %.1f chi2 %.1f'%(p[0],p[1],p[3])) for p in I],'shifted places passing %d/50'%c_,flush=True); return I
def others(ra,de,day,mx=6):
    L=pix.lst(ra,de); o=[]
    for i,v in sorted(L.items(),key=lambda q:'irzg'.find(q[1][2])):
        if i[4:10]==day or len(o)>=mx: continue
        try:
            q=pix.cut(v[0],v[1],ra,de)
            if q is None: continue
            s,x,y,*_=q
            if min(x,y,s.shape[1]-x,s.shape[0]-y)<25: continue
            G,b=pix.snmap(s); iy,ix=np.indices(s.shape); m=np.hypot(ix-x,iy-y)*.262<.6; o.append((i[4:10]+v[2],round(float(G[m].max()),1)))
        except Exception: pass
    return o
if __name__=='__main__':
    f=pickle.load(open(D9+'a2.pkl','rb')); f['g']=c.M(37,tr(X0))
    for k,b,mj in (('c4d_190129_050548','r',58512.2130),('c4d_190129_050647','r',58512.2136)):
        for p in test(f,k,b,mj): print('   other nights',others(p[7],p[8],k[4:10]),flush=True)
