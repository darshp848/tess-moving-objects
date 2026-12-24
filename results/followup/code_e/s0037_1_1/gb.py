from d0 import *; from scipy.stats import chi2
c.SIG=10.; S=pickle.load(open(D9+'a_cloud.pkl','rb')); PK=pickle.load(open(D9+'ga.pkl','rb')); X=[59274.33449,59275.27572]; P=c.places(S,[T0(m) for m in X],l.site); trk=tr(1215.6); g=l.G(37,trk).ground([T0(m) for m in X])
import det2,pix; pix.D='/root/work/fu37/img/'
Q={}
for k,v in ((0,'decam-970178-N18'),(1,None)):
    pass
def shape(sel,n):
    out=[]
    for o in sel:
        v=('ls-dr10',o[7])
        if v[1] not in Q:
            d=det2.detect(*v); Q[v[1]]=d
        d=Q[v[1]]; h=np.hypot((d['ra']-o[0])*.86,d['dec']-o[1])*3600; j=h.argmin(); out.append((round(float(h[j]),1),round(float(d['sn'][j]),1),round(float(d['sharp'][j]),2),round(float(d['wide'][j]),2)))
    return out
SHP=[]
for n in (0,1): r_=shape(PK[n][0],0); SHP.append(np.array([(.8<a[2]<1.2) and (.8<a[3]<1.25) and a[0]<.8 for a in r_]))
def run(sh=(0,0),smin=5.,star=True):
    Z=[]; sel=[]
    for n,((o,a,d,cd,iv),(ra,de)) in enumerate(zip(PK,P)):
        v=np.array([[x[4]-sh[0],x[5]-sh[1]] for x in o]); k=(np.einsum('ni,ij,nj->n',v,iv,v)<5.99)&np.array([x[6]<5 and x[2]>=smin for x in o])&(SHP[n]|(not star)); sel.append(([o[i] for i in np.flatnonzero(k)],v[k])); Z.append(np.c_[(ra-a)*cd,de-d]*3600)
    W=np.c_[Z[0],Z[1]]; iv=np.linalg.inv(np.cov(W.T)+4*np.eye(4)); R=[]
    for i,u in enumerate(sel[0][1]):
        for j,q in enumerate(sel[1][1]):
            w=np.r_[u,q]
            if w@iv@w>25: continue
            s=((W-w)**2).sum(1).argsort()[:4]; o1,o2=sel[0][0][i],sel[1][0][j]; Y=g.pl(np.array([known.sky2unit(o1[0]-sh[0]/3600/PK[0][3],o1[1]-sh[1]/3600),known.sky2unit(o2[0]-sh[0]/3600/PK[1][3],o2[1]-sh[1]/3600)])); p,ch,el=g.fit(S['p'][s],np.broadcast_to(Y,(4,2,2)),.2); m=ch.argmin()
            if ch[m]<chi2.isf(.01,4): R.append((float(ch[m]),o1,o2,{e:round(float(x[m]),2) for e,x in el.items()},p[m]))
    return sel,sorted(R,key=lambda r:r[0])
if __name__=='__main__':
    sel,R=run(star=False); print('all shapes: pairs',len(R),[(r[1][:2],shape([r[1]],0),r[2][:2],shape([r[2]],0)) for r in R]); sel,R=run(); print('star-like only:','sources in ellipse',[len(s[0]) for s in sel],'pairs that fit',len(R))
    s1,s2=[shape([r[k] for r in R],0) for k in (1,2)]
    for r,a,b in zip(R,s1,s2): print('chi2 %.1f'%r[0],{k:r[3][k] for k in 'raeiq'},'| RA %.5f Dec %.5f S/N %.1f'%r[1][:3],'raw(dist,S/N,sharp,wide)',a,'| RA %.5f Dec %.5f S/N %.1f'%r[2][:3],b)
    G_=np.random.default_rng(1); ct=[len(run((G_.uniform(-60,60),G_.choice([-1,1])*G_.uniform(25,120)))[1]) for _ in range(40)]; print('40 shifted clouds: mean pairs %.2f, share with any %.2f'%(np.mean(ct),np.mean(np.array(ct)>0))); pickle.dump(R,open(D9+'gb.pkl','wb'))
