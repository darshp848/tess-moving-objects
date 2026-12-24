"""Rule 7. feb2.py sources|inject|control|look"""
import sys,json,glob; from joint import *; from q import *; import q as Q
from r5w import width
J=json.load(open("feb.json"))
def ccdcat(ref,ext,refs,mag,add=None,fw=None,cache={}):
    """All star-like sources of one CCD with S/N >= 5 and no fixed source (S/N < 5) in the older images."""
    m=Im(f'{ref}_ooi_{ext}',crop=None,width=fw); 
    if add is not None: x,y=m.w.all_world2pix(add[0],add[1],0,quiet=True); g=(x>15)&(x<2030)&(y>15)&(y<4078); m.build([(a,b,c) for a,b,c in zip(x[g],y[g],add[2][g])])
    if (ext,) not in cache:
        L=[]
        for r in refs:
            z=Im(r,crop=None); z.sn=z.sn.astype(np.float32); z.d=z.a=z.bad=z.sd=None; L.append(z)
        cache[(ext,)]=L
    R=cache[(ext,)]; s=m.sn; p=np.argwhere((s==maximum_filter(s,7))&(s>=5)); p=p[(p[:,0]>9)&(p[:,0]<s.shape[0]-10)&(p[:,1]>9)&(p[:,1]<s.shape[1]-10)]; y,x=p.T; dx=.5*(s[y,x+1]-s[y,x-1])/np.maximum(2*s[y,x]-s[y,x+1]-s[y,x-1],1e-3); dy=.5*(s[y+1,x]-s[y-1,x])/np.maximum(2*s[y,x]-s[y+1,x]-s[y-1,x],1e-3); X,Y=x+np.clip(dx,-.5,.5),y+np.clip(dy,-.5,.5); sn=s[y,x]; mg=m.zp-2.5*np.log10(sn*m.sd[y,x]/m.ap); ra,de=m.w.all_pix2world(X,Y,0); g=(mg>mag[0])&(mg<mag[1]); X,Y,sn,mg,ra,de=[v[g] for v in (X,Y,sn,mg,ra,de)]
    c=np.cos(np.radians(de)); o=np.array([np.max([np.nan_to_num(r.sample(ra+a/3600/c,de+b/3600),nan=-9.) for a in (-.3,0,.3) for b in (-.3,0,.3)],0) for r in R]); mx=o.max(0); g=((o>-8).sum(0)>=2)&(mx<5); w=np.array([width(m,a,b) for a,b in zip(X[g],Y[g])]).reshape(-1,2); k=((w>.65)&(w<1.35)).all(1)
    return [dict(ra=float(a),dec=float(b),sn=round(float(c_),1),mag=round(float(d),2),old=round(float(e),1),width=f_.round(2).tolist(),ext=ext,xy=[round(float(u_),1),round(float(v_),1)]) for a,b,c_,d,e,f_,u_,v_ in zip(ra[g][k],de[g][k],sn[g][k],mg[g][k],mx[g][k],w[k],X[g][k],Y[g][k])],m.depth,m.fw
P=np.load(str(D0)+"/"+J['post']); t=J['mjd']; O,_=orbits(P,[t]); U=O.seen(*observer(t,'W84'))[0]; md=np.median(U,1); RA,DE=[float(v) for v in known.unit2sky(md/np.linalg.norm(md))]; cd=np.cos(np.radians(DE)); E,N=f.offsets(U,RA,DE); C2=np.cov(E,N); iC=np.linalg.inv(C2); mu=np.array([E.mean(),N.mean()])
def chi(ra,de): d=np.array([(ra-RA)*cd*3600-mu[0],(de-DE)*3600-mu[1]]); return (d*(iC@d)).sum(0)
if __name__=='__main__':
    m_=sys.argv[1]
    if m_ in('sources','inject'):
        allc=[]; tot={}
        for ext,refs in J['ccds'].items():
            if m_=='sources':
                c,dep,fw=ccdcat(J['ref'],ext,refs,J['mag']); allc+=c; print(ext,'depth',round(dep,2),'FWHM "',round(fw*PX,2),'sources that pass on the CCD',len(c),flush=True)
            else:
                _,dep,fw=ccdcat(J['ref'],ext,refs,J['mag'])
                for mg in J['inject']:
                    rng=np.random.default_rng(int(mg*10)); k=rng.permutation(len(E)); k=k[chi(RA+E[k]/3600/cd,DE+N[k]/3600)<9.21]; kk=[k[0]]; [kk.append(q) for q in k[1:] if len(kk)<150 and np.hypot(E[q]-E[kk],N[q]-N[kk]).min()>10]; k=np.array(kk); ra,de=RA+E[k]/3600/cd,DE+N[k]/3600; c,_,_=ccdcat(J['ref'],ext,refs,J['mag'],add=(ra,de,np.full(len(ra),mg)),fw=fw); a=np.array([[o['ra'],o['dec']] for o in c]).reshape(-1,2); tot.setdefault(mg,np.zeros(len(ra),bool)); tot[mg]|=np.array([(np.hypot((a[:,0]-x)*cd,a[:,1]-y)*3600<1).any() for x,y in zip(ra,de)])
        if m_=='inject': [print('made-up magnitude',mg,'found',int(v.sum()),'of',len(v)) for mg,v in tot.items()]
        else: json.dump(allc,open('feb_sources.json','w'),indent=0); print('total',len(allc),'(places are written to feb_sources.json and used only by the next step)')
