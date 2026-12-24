"""Rule 1, steps 1 and 2: single-night sources of NSC DR2 in two exposures that fit one bound orbit with the TESS track."""
from c11 import *; import pickle, link_ground as l, pred11
from scipy.stats import chi2
D='/root/work/fu11/'; P=json.load(open(D+'pred11.json')); FW={'c4d_190214_081646':1.714,'c4d_190215_074213':1.455,'c4d_190227_075809':.80,'c4d_190227_092325':.856}
MAG=dict(g=(20.6,22.4),i=(19.8,21.6)); c.SIG=8.
def src(k,im,b,lo,hi):
    m=pickle.load(open(D+'obj_'+(k+' '+im).replace(' ','_')+'.pkl','rb')); o=[]
    for x in m:
        if int(x['ndet'])!=1: continue
        try: g=float(x[b+'mag']); e=float(x[b+'err']); w=float(x['fwhm'])
        except ValueError: continue
        if e>.217 or not lo<=g<=hi or not .7<w/FW[im]<1.3: continue
        o.append((float(x['ra']),float(x['dec']),g,1.0857/e,w,float(x['class_star'] or 0)))
    return o
def run(k,lab,S,m,ims,sh=(0,0)):
    pl=c.places(S,[i[1]+2400000.5+69.184/86400 for i in ims],pred11.site); N=[]
    for (im,mj,b),(ra,de) in zip(ims,pl):
        ra,de=ra[m],de[m]; a0,d0=np.median(ra),np.median(de); cd=np.cos(np.radians(d0)); X=np.array([(ra-a0)*cd,de-d0])*3600; iv=np.linalg.inv(np.cov(X)); L=[]
        for q in src(k+' '+lab,im,b,*MAG[b]):
            v=np.array([(q[0]-a0)*cd,q[1]-d0])*3600-sh
            if v@iv@v<5.99: L.append((*q,*v))
        N.append((mj,L,X,a0,d0,cd))
    A,B=N; Z=np.r_[A[2],B[2]]; iv=np.linalg.inv(np.cov(Z)+4*np.eye(4)); out=[]; g=l.G(11,tr(XT if k=='X' else XC)).ground([A[0]+2400000.5+69.184/86400,B[0]+2400000.5+69.184/86400]); idx=np.flatnonzero(m)
    for a in A[1]:
        for q in B[1]:
            w=np.r_[a[-2:],q[-2:]]
            if w@iv@w>25: continue
            j=idx[((Z.T-w)**2).sum(1).argsort()[:6]]; s=lambda n,z:(z[0]-sh[0]/3600/n[5],z[1]-sh[1]/3600); Y=g.pl(np.array([known.sky2unit(*s(A,a)),known.sky2unit(*s(B,q))]))
            p,ch,el=g.fit(S['p'][j],np.broadcast_to(Y,(len(j),2,2))); b=ch.argmin()
            if ch[b]<chi2.isf(.01,4) and (lab=='all' or el['i'][b]<90): out.append(dict(a=a,q=q,chi=float(ch[b]),el={e:float(v[b]) for e,v in el.items()},p=p[b].tolist()))
    return len(A[1]),len(B[1]),sorted(out,key=lambda o:o['chi'])
if __name__=='__main__':
    res={}
    for k in 'CX':
        ims=[i for i in pred11.IM[k] if i[2]!='z']
        for lab,S,m in pred11.clouds(k):
            if lab=='fwd': c.SIG=30.
            else: c.SIG=8.
            na,nb,o=run(k,lab,S,m,ims); res[k+lab]=o; print(k,lab,'sources in ellipse',na,nb,'pairs that fit',len(o),flush=True)
            for x in o: print('   chi2 %.1f'%x['chi'],{e:round(v,2) for e,v in x['el'].items()},'g RA %.5f Dec %.5f mag %.2f S/N %.0f fwhm %.2f | i RA %.5f Dec %.5f mag %.2f S/N %.0f fwhm %.2f'%(*x['a'][:5],*x['q'][:5]))
            rng=np.random.default_rng(1); cn=[]
            for _ in range(40):
                r,t=rng.uniform(150,500),rng.uniform(0,2*np.pi); cn.append(len(run(k,lab,S,m,ims,np.array([r*np.cos(t),r*np.sin(t)]))[2]))
            print('   40 shifted places: mean %.2f, share with any %.2f'%(np.mean(cn),np.mean(np.array(cn)>0)),flush=True)
    json.dump(res,open(D+'link11.json','w'))
