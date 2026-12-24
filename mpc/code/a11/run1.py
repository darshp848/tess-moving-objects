"""Positions, shape, S/N and artificial copies."""
from meas import *
LIST=[('c4d_140813_095040','347513-N6'),('c4d_181002_055315','779928-S25'),('c4d_181002_055503','779929-S30'),('c4d_181103_040710','790265-S24'),('c4d_181103_041058','790266-S24'),('c4d_181103_042924','790272-S23'),('c4d_181104_043623','790582-S23')]
cl={r['name']:r for r in json.load(open(S+'a11/hits.json'))}; cl.update({c['image']:c for c in json.load(open(S+'shared/claimed.json'))['A11']}); import glob
GF=lambda ra,de:I+'gaia_%.2f_%.2f.csv'%(ra,de)
C0=1.0
if __name__=='__main__':
    rng=np.random.default_rng(1124); out={}
    for n,i in LIST:
        c=cl[n]; F=Frame(i); P,o,sn,r,r0,nb=build(F); R=stars(F,P,(o,sn,r,r0),GF(c['ra'],c['dec'])); x0,y0=map(float,F.w.all_world2pix(c['ra'],c['dec'],0)); q0=tie(R,x0,y0,C0)
        # peak of the forced fit within 1 arcsec, then the free fit
        x0-=0; best=max(((forced(F,P,x0+a,y0+b)[0],x0+a,y0+b) for a in np.arange(-4,4.1,1) for b in np.arange(-4,4.1,1) if np.hypot(a,b)<=3.9)); T=psffit(F,P,best[1],best[2]); W=psffit(F,P,best[1],best[2],wid=True); wd=np.array([psffit(F,P,s[2],s[3],wid=True)[8] for s in R[R[:,4]>60][:80]])
        T4={}
        for lab,a in dict(quad=(2,1e9,True),lin=(1,1e9,True),loc=(1,1300,True),nocol=(2,1e9,False),cub=(2,2000,True)).items():
            t=tie(R,T[0],T[1],C0,*a); T4[lab]=(sky(F,T[0],T[1],t['d']),t)
        (ra,de),t=T4['quad']; cd=np.cos(np.radians(de)); E=empties(F,P,T[0],T[1],300,rng); ff=np.array([forced(F,P,*e)[0] for e in E]); J=[]
        for x,y in E:
            X,Y=int(np.floor(x+.5)),int(np.floor(y+.5)); m=np.clip(at(P,x-X,y-Y),0,None)*T[2]; s=np.s_[Y-H:Y+H+1,X-H:X+H+1]; k=F.a[s].copy(); F.a[s]+=m+rng.normal(size=m.shape)*np.sqrt(m/F.gain); z=rng.normal(size=2)*.4; b=psffit(F,P,x+z[0],y+z[1]); F.a[s]=k
            if b: J.append((b[0]-x,b[1]-y,b[2]/T[2],b[4],b[5]))
        J=np.array(J); M=F.w.pixel_scale_matrix; ey=abs(M[0,1])>abs(M[0,0]); se,sn_=(1,0) if ey else (0,1); inj=[rob(J[:,se])*.263,rob(J[:,sn_])*.263]; fe=[T[4+se]*.263,T[4+sn_]*.263]; cen=[max(a,b) for a,b in zip(inj,fe)]; bias=[float(np.median(J[:,se])*.263),float(np.median(J[:,sn_])*.263)]
        sne=T[2]/rob(ff); snr=min(sne,T[2]/T[3],1/rob(J[:,2])); X,Y=int(T[0]+.5),int(T[1]+.5); yg,xg=np.ogrid[:F.a.shape[0],:F.a.shape[1]]; near=np.hypot(xg-T[0],yg-T[1])<F.f; fl=int((F.dq[near]!=0).sum()); edge=min(T[0],T[1],F.a.shape[1]-1-T[0],F.a.shape[0]-1-T[1])
        out[n]=dict(id=i,filter=F.h0['FILTER'][0],ra=ra,dec=de,mjd_mid=F.mid,x=T[0],y=T[1],flux=T[2],eflux_fit=T[3],eflux_empty=rob(ff),eflux_inj=rob(J[:,2])*T[2],sn=snr,sn_fit=T[2]/T[3],sn_empty=sne,chi2=T[6],width=W[8],ewidth=W[9],star_width=[float(np.median(wd)),float(rob(wd))],cen=cen,inj=inj,fit=fe,bias=bias,n_inj=len(J),tie=t['tie'],rms=t['rms'],mad=t['mad'],n_gaia=t['n'],col=t['col'],ecol=t['ecol'],flag_near=fl,edge=edge,n_psf=nb,fwhm=F.f*.263,cov=F.cov,exptime=F.h0['EXPTIME'],program=F.h0['PROPID'],expnum=F.h0['EXPNUM'],dateobs=F.h0['DATE-OBS'],openshut=F.h0.get('OPENSHUT'),mjdobs=F.h0['MJD-OBS'],mjdend=F.h0['MJD-END'],zd=F.h0.get('ZD'),alt={l:[(a[0][0]-ra)*cd*3600,(a[0][1]-de)*3600,a[1]['n']] for l,a in T4.items()})
        u=out[n]; print(n,u['filter'],'%.7f %.7f'%(ra,de),'claim E %+.2f N %+.2f'%((ra-c['ra'])*cd*3600,(de-c['dec'])*3600),'S/N fit %.1f empty %.1f inj %.1f'%(u['sn_fit'],sne,1/rob(J[:,2])),'chi2 %.2f wid %.2f+-%.2f stars %.2f+-%.2f'%(T[6],W[8],W[9],*u['star_width']),'cen %.3f %.3f (inj %.3f %.3f)'%(*cen,*inj),'bias %.3f %.3f'%tuple(bias),'tie %.3f %.3f rms %.3f %.3f mad %.3f %.3f n %d'%(*t['tie'],*t['rms'],*t['mad'],t['n']),'col %.3f %.3f'%tuple(t['col']),'flag',fl,'edge %.0f'%edge,'psf*',nb,'ncov %.2f'%F.cov,{l:[round(q,3) for q in a] for l,a in u['alt'].items()},flush=True)
        json.dump(out,open(S+'a11/run1.json','w'),indent=1,default=float)
