"""One predicted exposure: star-like sources with no fixed source in older images inside the 99% ellipse. r5.py CONFIG.json inject|control|look
CONFIG: ref, mjd (middle), code, refs [..], veto (largest S/N allowed in the older images), mag [lo, hi], inject [..], post (samples)"""
import sys,json; import q as Q; from q import *
from scipy.optimize import least_squares; import joint as JJ
c=json.load(open(sys.argv[1])); P=np.load(D0/c['post']); O,_=JJ.orbits(P,[c['mjd']]); ob=JJ.observer(c['mjd'],c['code']); U=O.seen(*ob)[0]; md=np.median(U,1); RA,DE=[float(v) for v in JJ.known.unit2sky(md/np.linalg.norm(md))]; E,N=f.offsets(U,RA,DE); C2=np.cov(E,N)+np.eye(2)*.1**2; mu=np.array([E.mean(),N.mean()]); iC=np.linalg.inv(C2); cd=np.cos(np.radians(DE))
crop=(RA,DE,c.get('crop',1300)); M0=Im(c['ref'],crop=crop); R=[Im(r,crop=crop) for r in c['refs']]
print(c['ref'],M0.filt,'depth',round(M0.depth,2),'FWHM "',round(M0.fw*PX,2),'t header',M0.t,'place %.6f %.6f'%(RA,DE),'sigma',np.sqrt(np.linalg.eigvalsh(C2))[::-1].round(1),'area of the 99% ellipse arcmin2',round(float(np.pi*9.21*np.sqrt(np.linalg.det(C2))/3600),2),flush=True)
def width(m,x,y):
    X,Y=int(round(x)),int(round(y)); r=9; k=m.a[Y-r:Y+r+1,X-r:X+r+1]; yy,xx=np.mgrid[Y-r:Y+r+1,X-r:X+r+1]
    if k.shape!=yy.shape: return np.nan,np.nan
    ok=~m.bad[Y-r:Y+r+1,X-r:X+r+1]&(np.hypot(xx-x,yy-y)<2.2*m.fw)
    try: q=least_squares(lambda p:((p[0]*np.exp(-(xx-p[1])**2/2/p[3]**2-(yy-p[2])**2/2/p[4]**2)+p[5]-k)[ok]),[np.nanmax(k),x,y,m.s,m.s,0.]).x
    except Exception: return np.nan,np.nan
    return abs(q[3])/m.s,abs(q[4])/m.s
def cat(m):
    """All sources of the crop that pass every test except the place."""
    p=np.argwhere((m.sn==maximum_filter(m.sn,7))&(m.sn>=5)); p=p[(p[:,0]>9)&(p[:,0]<m.sn.shape[0]-10)&(p[:,1]>9)&(p[:,1]<m.sn.shape[1]-10)]; y,x=p.T; s=m.sn; dx=.5*(s[y,x+1]-s[y,x-1])/np.maximum(2*s[y,x]-s[y,x+1]-s[y,x-1],1e-3); dy=.5*(s[y+1,x]-s[y-1,x])/np.maximum(2*s[y,x]-s[y+1,x]-s[y-1,x],1e-3); X,Y=x+np.clip(dx,-.5,.5),y+np.clip(dy,-.5,.5); sn=s[y,x]; mag=m.zp-2.5*np.log10(sn*m.sd[y,x]/m.ap); ra,de=m.w.all_pix2world(X,Y,0); g=(mag>c['mag'][0])&(mag<c['mag'][1]); X,Y,sn,mag,ra,de=[v[g] for v in (X,Y,sn,mag,ra,de)]
    o=np.array([np.max([np.nan_to_num(r.sample(ra+a/3600/cd,de+b/3600),nan=-9.) for a in (-.3,0,.3) for b in (-.3,0,.3)],0) for r in R]); see=(o>-8).sum(0)>=min(2,len(R)); mx=o.max(0); g=see&(mx<c['veto']); w=np.array([width(m,a,b) for a,b in zip(X[g],Y[g])]).reshape(-1,2); k=((w>.65)&(w<1.35)).all(1); return dict(ra=ra[g][k],de=de[g][k],sn=sn[g][k],mag=mag[g][k],old=mx[g][k],w=w[k],xy=np.c_[X[g][k],Y[g][k]])
def inside(s,sh=(0.,0.),lim=9.21): d=np.c_[(s['ra']-RA)*cd*3600-sh[0],(s['de']-DE)*3600-sh[1]]-mu; q=(d@iC*d).sum(1); return np.where(q<lim)[0],q
def ok_place(e,n): x,y=M0.w.all_world2pix(RA+e/3600/cd,DE+n/3600,0); return 25<x<M0.a.shape[1]-25 and 25<y<M0.a.shape[0]-25
if __name__=='__main__':
    rng=np.random.default_rng(4)
    if sys.argv[2]=='inject':
        for mg in c['inject']:
            j=[k for k in rng.permutation(len(E)) if ok_place(E[k]+0,N[k])][:150]; 
            # spread over the crop so that they do not sit on each other
            sh=rng.uniform(-120,120,(len(j),2)); g=[ok_place(E[k]+a,N[k]+b) for k,(a,b) in zip(j,sh)]; ra=RA+(E[j]+sh[:,0])[g]/3600/cd; de=DE+(N[j]+sh[:,1])[g]/3600; x,y=M0.w.all_world2pix(ra,de,0); K=Im(c['ref'],add=[(a,b,mg) for a,b in zip(x,y)],width=M0.fw,crop=crop); s=cat(K); f_=np.array([(np.hypot((s['ra']-a)*cd,s['de']-b)*3600<1).any() for a,b in zip(ra,de)]) if len(s['ra']) else np.zeros(len(ra)); print('made-up sources of magnitude',mg,'found',int(f_.sum()),'of',len(ra),flush=True)
    s=cat(M0)
    if sys.argv[2]=='control':
        n=[]; t=0; ex=4*np.sqrt(np.linalg.eigvalsh(C2))[-1]
        while len(n)<200 and t<200000:
            t+=1; a,b=rng.uniform(-300,300,2)
            if np.array([a,b])@iC@np.array([a,b])<4*9.21: continue
            th=np.linspace(0,2*np.pi,12); L=np.linalg.cholesky(C2)*3.03
            if np.mean([ok_place(a+v[0],b+v[1]) for v in (L@np.array([np.cos(th),np.sin(th)])).T])<.75: continue
            n.append(len(inside(s,(a,b))[0]))
        n=np.array(n); print('all such sources in the crop',len(s['ra']),'(the target is not looked at) shifted ellipses',len(n),'with a source',int((n>0).sum()),'mean number',n.mean().round(3) if len(n) else None)
    if sys.argv[2]=='look':
        k,q=inside(s); print('sources inside the 99% ellipse',len(k))
        for i in np.argsort(q)[:6]: print('  chi2',round(float(q[i]),1),'E N from the middle',round(float((s['ra'][i]-RA)*cd*3600),2),round(float((s['de'][i]-DE)*3600),2),'RA Dec %.6f %.6f'%(s['ra'][i],s['de'][i]),'S/N',round(float(s['sn'][i]),1),'mag',round(float(s['mag'][i]),2),'largest old S/N',round(float(s['old'][i]),1),'width',s['w'][i].round(2),'xy',s['xy'][i].round(1))
