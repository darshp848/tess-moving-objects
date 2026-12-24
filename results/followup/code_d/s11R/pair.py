"""Rule 7, steps 2 and 3: every February source is joined with TESS and 27 April; the orbit's place is looked up in the subtracted VST maps. pair.py control|look"""
import sys,json; import vst; from vst import *
from scipy.stats import chi2 as c2d
SRC=json.load(open('feb_sources.json')); G=[tuple(o) for o in json.load(open('ground.json'))]; TF=58529.352350
def maps():
    Z=np.load(D+'vst_diff.npz'); F,S=Z['F'],Z['S']; ok=np.isfinite(F)&np.isfinite(S); w=np.where(ok,1/S**2,0); ws=w.sum(0); T=np.where(ok,F*w,0).sum(0)/np.maximum(ws,1e-12); sn=T*np.sqrt(ws); mn=np.where(ok,F/S,99.).min(0); n=ok.sum(0); mg=25-2.5*np.log10(np.maximum(T,1e-3)); good=(sn>=5)&(mn>=2)&(mg>21.5)&(mg<22.9)&(sn==maximum_filter(sn,5)); return sn,mg,n,good,F,S
def orbit3(s):
    obs=G+[(TF,'W84',s['ra'],s['dec'],.15)]; b=fitbest(obs,n=3,it=10); Pp=np.random.default_rng(0).multivariate_normal(b['p'],b['cov'],200); Pp[0]=b['p']; O,_=orbits(Pp,[TM[0]]); e,n=f.offsets(O.seen(*observer(TM[0],'309'))[0],RA,DE); return b,e,n
if __name__=='__main__':
    sn,mg,n,good,F,S=maps(); F0=np.load(D+'vst_maps.npz')['F']; B=np.nanmean(np.where(np.isfinite(F),F0-F,np.nan),0); T_=10**(.4*(25-mg)); good&=(n>=2)&(np.nan_to_num(B,nan=1e9)<T_); F0=None
    SG=1.5/2.355
    def star(y,x):
        if not(8<y<NY-9 and 8<x<NX-9): return False
        w=np.where(np.isfinite(F[:,y-6:y+7,x-6:x+7]),1/S[:,y-6:y+7,x-6:x+7]**2,0); c=np.where(w>0,np.nan_to_num(F[:,y-6:y+7,x-6:x+7])*w,0).sum(0)/np.maximum(w.sum(0),1e-12); b_,a_=np.mgrid[-6:7,-6:7]*G_; r_=np.hypot(a_,b_)<1.6
        q=least_squares(lambda p:((p[0]*np.exp(-(a_-p[1])**2/2/p[3]**2-(b_-p[2])**2/2/p[4]**2)+p[5]-c)[r_])/c.max(),[c.max(),0,0,.9,.9,0.]).x; wd=np.sqrt(np.maximum(q[3:5]**2-SG**2,1e-4))/SG; return bool(((wd>.65)&(wd<1.35)).all())
    def speed(y,x):
        Q=[];tt=[];er=[]
        for k in range(4):
            Z=F[k,y-5:y+6,x-5:x+6]/S[k,y-5:y+6,x-5:x+6]
            if not np.isfinite(Z).all(): continue
            b,a=np.unravel_index(Z.argmax(),Z.shape)
            if not(0<a<10 and 0<b<10): return 99.,0.,None
            Q.append(np.array([a-5+.5*(Z[b,a+1]-Z[b,a-1])/max(2*Z[b,a]-Z[b,a+1]-Z[b,a-1],1e-3),b-5+.5*(Z[b+1,a]-Z[b-1,a])/max(2*Z[b,a]-Z[b+1,a]-Z[b-1,a],1e-3)])*G_); tt.append((TM[k]-TM[0])*24); er.append(np.hypot(.04,SG*1.41/max(Z.max(),1.)))
        if len(Q)<2: return 99.,0.,None
        dt=tt[-1]-tt[0]; r=(Q[-1]-Q[0])/dt; se=np.hypot(er[0],er[-1])/dt; vp=(MOV[3]-MOV[0])/((TM[3]-TM[0])*24); return float(np.hypot(*r)/se),float(np.hypot(*(r+vp))/se),((r+vp).round(2).tolist(),round(float(se),2))
    import vstd
    g6=[(int(round(o['n']/G_+1400)),int(round(o['e']/G_+2200))) for o in vstd.cat(F,S)[0]]
    p=np.argwhere(good); p=[(y,x) for y,x in p if (n[y,x]==2 and star(y,x) and (lambda v:v[0]<3.6 and v[1]>3)(speed(y,x))) or (n[y,x]>2 and any(np.hypot(y-a,x-b)<4 for a,b in g6))]; print('kept: 2 frames',sum(n[y,x]==2 for y,x in p),'3 or 4 frames',sum(n[y,x]>2 for y,x in p)); yy,xx=np.array(p).reshape(-1,2).T; E=(xx-2200)*G_; N=(yy-1400)*G_; rng=np.random.default_rng(6); SH=[(0.,0.)]
    while len(SH)<201:
        a=(rng.uniform(-250,250),rng.uniform(-130,130))
        if np.hypot(*a)>20: SH.append(a)
    print('places in the VST maps with a source in one or more frames',len(E),'(leftovers of stars included)'); cnt=np.zeros(201); hits=[]; nf=0; sg=[]
    for s in SRC:
        b,e,q=orbit3(s); pr=c2d.sf(b['chi2'],b['dof'])
        if pr<.01 or not np.isfinite(e).all(): continue
        nf+=1; C=np.cov(e,q)+np.eye(2)*.25**2; iC_=np.linalg.inv(C); m=np.array([e[0],q[0]]); sg.append(np.sqrt(np.linalg.eigvalsh(C)))
        for k,sh in enumerate(SH):
            d=np.c_[E,N]-m-np.array(sh); c=(d@iC_*d).sum(1); h=np.where(c<9.21)[0]; cnt[k]+=len(h)>0
            if k==0:
                for i in h: hits.append(dict(feb=s,chi2=round(b['chi2'],2),el={a:round(v,4) for a,v in b['el'].items()},vst_pred=m.round(2).tolist(),sigma=np.sqrt(np.linalg.eigvalsh(C)).round(2).tolist(),vst=(round(float(E[i]),2),round(float(N[i]),2)),place_chi2=round(float(c[i]),2),ra=RA+E[i]/3600/cd,dec=DE+N[i]/3600,sn=round(float(sn[yy[i],xx[i]]),1),mag=round(float(mg[yy[i],xx[i]]),2),frames=int(n[yy[i],xx[i]]),each=(F[:,yy[i],xx[i]]/S[:,yy[i],xx[i]]).round(1).tolist()))
    print('size of the VST regions, sigma "',np.median(sg,0).round(1)); print('February sources',len(SRC),'that fit one orbit',nf); print('shifts with a pair',int((cnt[1:]>0).sum()),'of 200, mean number',cnt[1:].mean())
    if sys.argv[1]=='look': print('TARGET pairs',len(hits)); [print(h) for h in hits]
    else: print('(target not printed)')
