"""Rule 4b: f minus the g image of 30 June 2022.  diff4.py: controls, depth.  diff4.py target: leads"""
from img import *; import gc
from scipy.ndimage import map_coordinates,binary_dilation,gaussian_filter
TG='target' in sys.argv; TILE,KH=512,5; C,S=cloud(40000,-120,60,h=4.); C1=json.load(open(D+'centres.json'))['c4d_190216_083251']; t=C1[2]+C1[3]/2/86400; ra,de=230.47977,-40.49249; OE,ON=f.offsets(C.at(t,'decam'),ra,de); OT=cKDTree(np.c_[OE,ON]); dd=OT.query(np.c_[OE,ON],k=2)[0][:,1]; lim=lambda dn:np.where(dn>3,5.,1.5)
Ts=[]
for n in ('decam-1110894-S17','decam-1110894-S11','decam-1110894-S18'):
    q=Im(n,ra,de,59760.,'feb',5000,band='g'); q.sn=q.sn.astype('f4'); 
    for a in ('w','fl','err','n','E','N','sky','good','m'): q.__dict__.pop(a,None)
    Ts.append(q); gc.collect()
R=pickle.load(open(D+'cmp_feb.pkl','rb')); sT=np.mean([q.sig for q in Ts]); dmT=np.mean([q.dm for q in Ts]); print('template FWHM "',round(sT*2.355*.262,2),'zero point shifts',[round(q.dm,2) for q in Ts],flush=True)
rng=np.random.default_rng(1); SH=[]
while len(SH)<200:
    a,b=rng.uniform(-480,480,2)
    if np.hypot(a,b)>60: SH.append((a,b))
ctl=np.zeros(200); cov=np.zeros(200); tot=0; INJ={}; LD=[]; K=[(i,j) for i in range(-KH,KH+1) for j in range(-KH,KH+1) if i*i+j*j<=KH*KH+1]
for k in (28,21):
    M=Im('c4d_190216_083251_%s_'+str(k),ra,de,t,'feb',5000,band='g'); H,W=M.d.shape; gy,gx=np.mgrid[0:H+64:64,0:W+64:64]; r0,d0=M.W.all_pix2world(gx+M.x0,gy+M.y0,0); r0=r0-M.off[0]/3600/M.c; d0=d0-M.off[1]/3600; b=np.zeros((H,W)); bb=np.ones((H,W),bool); yy,xx=np.indices((H,W),dtype='f4')
    for q in Ts:
        u,v=q.W.all_world2pix(r0+q.off[0]/3600/q.c,d0+q.off[1]/3600,0); X,Y=[map_coordinates(z,[yy/64,xx/64],order=1) for z in (u-q.x0,v-q.y0)]; ins=(X>6)&(Y>6)&(X<q.d.shape[1]-7)&(Y<q.d.shape[0]-7)
        if ins.mean()<.001: continue
        z=map_coordinates(q.d,[Y,X],order=3,cval=0); zb=map_coordinates(q.bad.astype(float),[Y,X],order=1,cval=1)>.02; use=ins&~zb&bb; b[use]=z[use]; bb[use]=False
    a=M.d; BA=binary_dilation(M.bad,iterations=KH); bad=BA|bb; print('CCD',k,'usable share',(~bad).mean().round(3),flush=True); Df=np.zeros((H,W)); wt=np.zeros((H,W)); VV=np.zeros((H,W)); sky=1.48*np.median(abs(b[~bb])); KER={}
    gs=G_=M.G; X,Y=M.xy((gs['ra']-ra)*M.c*3600,(gs['de']-de)*3600)
    for y0 in range(0,H-100,TILE//2):
        for x0 in range(0,W-100,TILE//2):
            y1,x1=min(H,y0+TILE),min(W,x0+TILE); g=~bad[y0:y1,x0:x1]
            if g.sum()<.15*g.size: continue
            pa=np.pad(a,KH)[y0:y1+2*KH,x0:x1+2*KH]; h,w=y1-y0,x1-x0; t_=b[y0:y1,x0:x1]; sig=np.sqrt(sky**2+np.maximum(gaussian_filter(t_,1),0)*.03*sky+(.03*t_)**2); Pm=np.stack([pa[KH+i:KH+i+h,KH+j:KH+j+w][g] for i,j in K]+[np.ones(g.sum())]).astype('f4'); s=sig[g]; y=t_[g]; use=np.ones(len(y),bool)
            for _ in range(2): Q=(Pm[:,use]/s[use]).astype(float); A_=Q@Q.T; c=np.linalg.solve(A_+np.eye(len(Q))*1e-6*np.trace(A_)/len(Q),Q@(y[use]/s[use])); r=(y-c@Pm)/s; use=abs(r)<5
            m=sum(c[z]*pa[KH+i:KH+i+h,KH+j:KH+j+w] for z,(i,j) in enumerate(K))+c[-1]; ty,tx=[1-abs(np.arange(n)+.5-n/2)/(n/2)+1e-3 for n in (h,w)]; q_=np.outer(ty,tx); Df[y0:y1,x0:x1]+=q_*(m-t_); wt[y0:y1,x0:x1]+=q_; VV[y0:y1,x0:x1]+=q_*sig**2; KER[(y0+h//2,x0+w//2)]=c[:-1]
    ok=wt>0; Df[ok]/=wt[ok]; VV[ok]/=wt[ok]; bad|=~ok; Df[bad]=0; iv=np.where(bad,0,1/np.maximum(VV,1e-12)); kk=np.arange(-10,11); ker=np.exp(-(kk[:,None]**2+kk**2)/2/sT**2); ker/=ker.sum(); num=fftconvolve(Df*iv,ker,'same'); den=np.maximum(fftconvolve(iv,ker**2,'same'),1e-15); good=den>.4*np.median(den[~bad]); z=np.where(good,num/np.sqrt(den),np.nan); n_=80; ny,nx=-(-H//n_),-(-W//n_); al=1.48*np.nanmedian(abs(z)); e=np.array([[1.48*np.nanmedian(abs(v)) if np.isfinite(v:=z[j*n_:(j+1)*n_,i*n_:(i+1)*n_]).sum()>600 else al for i in range(nx)] for j in range(ny)]); sd=zoom(np.pad(median_filter(e,3),1,mode='edge'),n_,order=1)[n_:n_+H,n_:n_+W]; sn=np.nan_to_num(z/sd); fl=np.where(good,num/den,0); zpT=25.-dmT; mag=lambda v: zpT-2.5*np.log10(np.maximum(v,1e-9)); print('  5-sigma depth of the difference 10/50/90',np.percentile(mag(5*sd[good]/np.sqrt(den[good])),[10,50,90]).round(2),flush=True)
    br=(gs['G']<18.5)&np.isfinite(X)&(X>-50)&(X<W+50)&(Y>-50)&(Y<H+50); BS=cKDTree(np.c_[X[br],Y[br]]); knorm=ker[9:12,9:12].sum()
    # flux of fixed sources in the 2022 image on the same grid
    tn=fftconvolve(np.where(bb,0,b),ker,'same')/(ker**2).sum(); 
    def fixed(j,i): v=tn[max(j-2,0):j+3,max(i-2,0):i+3]; return float(v.max())
    tsd=1.48*np.median(abs(tn[~bad]-np.median(tn[~bad])))
    p=np.argwhere((sn==maximum_filter(sn,5))&(sn>=5.5)); p=p[(p[:,0]>3)&(p[:,1]>3)&(p[:,0]<H-4)&(p[:,1]<W-4)]; j,i=p.T; sh=np.array([Df[a_-1:a_+2,b_-1:b_+2].sum() for a_,b_ in p])/np.maximum(fl[j,i]*knorm,1e-9); mg=mag(fl[j,i]); far=BS.query(np.c_[i,j])[0]*.262>1.5; fx=np.array([fixed(a_,b_) for a_,b_ in p]); nf=(fx<3.5*tsd)|(fl[j,i]>3*fx); basic=far&nf; TA=cKDTree(np.c_[i,j][basic]); crowd=np.array([len(v) for v in TA.query_ball_point(np.c_[i,j],45/.262)]); shp=lambda s_,v:(s_>.55-2.4/v)&(s_<1.35+2.4/v); lead=basic&(mg>21.6)&(mg<23.4)&shp(sh,sn[j,i])&(crowd<=4); print('  residues S/N>5.5',len(p),'basic',basic.sum(),'leads on the CCD',lead.sum(),flush=True)
    rr,dc=M.W.all_pix2world(i+M.x0,j+M.y0,0); E=(rr-ra)*M.c*3600-M.off[0]; N=(dc-de)*3600-M.off[1]; q=np.c_[E,N][lead]; xo,yo=M.xy(OE,ON); on=(xo>25)&(xo<W-25)&(yo>25)&(yo<H-25); cv=np.zeros(len(OE),bool); cv[on]=good[np.rint(yo[on]).astype(int),np.rint(xo[on]).astype(int)]; tot+=cv.mean(); print('  share of orbits covered',cv.mean().round(3))
    for s_,(u,v) in enumerate(SH):
        xs,ys=M.xy(OE[:3000]+u,ON[:3000]+v); o=(xs>8)&(xs<W-8)&(ys>8)&(ys<H-8); c_=np.zeros(3000,bool); c_[o]=good[np.rint(ys[o]).astype(int),np.rint(xs[o]).astype(int)]; cov[s_]+=c_.mean()
        if len(q): dn,jj=OT.query(q-np.array([u,v])); ctl[s_]+=(dn<lim(dd[jj])).sum()
    KP=np.array(list(KER)); KT=cKDTree(KP); o=np.where(cv)[0]
    for m_ in (21.8,22.2,22.6,22.8,23.,23.2,23.4):
        w_=INJ.setdefault(m_,{})
        for z_ in rng.choice(o,max(5,int(200*cv.mean()/.8))):
            x,y=float(xo[z_]),float(yo[z_]); X_,Y_=int(round(x)),int(round(y)); h=20; sl=np.s_[Y_-h:Y_+h+1,X_-h:X_+h+1]
            if not(h<X_<W-h and h<Y_<H-h): continue
            v,u=np.mgrid[sl]; G=10**(.4*(M.zp-M.dm-m_))*np.exp(-((u-x)**2+(v-y)**2)/2/M.sig**2)/2/np.pi/M.sig**2; c=KER[tuple(KP[KT.query([y,x])[1]])]; k2=np.zeros((2*KH+1,)*2)
            for z,(a_,b_) in enumerate(K): k2[KH-a_,KH-b_]=c[z]
            dt=np.where(bad[sl],0,Df[sl]+fftconvolve(G,k2,'same')); nu=fftconvolve(dt*iv[sl],ker,'same'); s2=np.where(good[sl],nu/np.sqrt(den[sl])/sd[sl],0); jj,ii=np.unravel_index(np.where(np.hypot(u-x,v-y)<2.5,s2,-9).argmax(),s2.shape); S_=s2[jj,ii]; F=nu[jj,ii]/den[sl][jj,ii]; s_h=dt[jj-1:jj+2,ii-1:ii+2].sum()/max(F*knorm,1e-9); fx_=fixed(Y_-h+jj,X_-h+ii)
            r='not detected' if S_<5.5 else 'magnitude' if not 21.4<mag(F)<23.6 else 'near a bright star' if BS.query([x,y])[0]*.262<=1.5 else 'fixed source' if not(fx_<3.5*tsd or F>3*fx_) else 'shape' if not shp(s_h,S_) else 'crowd' if len(TA.query_ball_point([x,y],45/.262))>3 else 'ok'; w_[r]=w_.get(r,0)+1; w_.setdefault('dm',[]).append(mag(F)-m_) if r=='ok' else 0
    if TG and len(q):
        dn,jj=OT.query(q)
        for z,(a_,b_) in enumerate(zip(np.where(lead)[0],zip(dn,jj))):
            if b_[0]<lim(dd[b_[1]]): V=[(r_.name.split('-')[1],r_.band,round(float(r_.at(E[a_],N[a_])[0]),1)) for r_ in R]; LD.append(dict(k=k,ra=float(rr[a_]-M.off[0]/3600/M.c),de=float(dc[a_]-M.off[1]/3600),E=float(E[a_]),N=float(N[a_]),sn=float(sn[j[a_],i[a_]]),mag=float(mg[a_]),sharp=float(sh[a_]),fixed=round(float(fx[a_]/tsd),1),snf=float(M.sn[j[a_],i[a_]]),code=int(M.m[j[a_],i[a_]]),x=int(i[a_]),y=int(j[a_]),other=[v for v in V if v[2]==v[2]]))
    np.savez_compressed(D+f'diff_{k}.npz',sn=sn.astype('f2')); del M,Df,VV,iv,num,den,z,b; gc.collect()
print('total share of orbits covered',round(float(tot),3))
for m_,w in INJ.items(): dm=w.pop('dm',[0]); n_=sum(w.values()); print('injected g',m_,'found',round(w.get('ok',0)/n_,2),w,'mag offset',np.median(dm).round(2))
g=cov>.6*tot; print('moved regions',g.sum(),'mean leads',ctl[g].mean().round(2),'none in',(ctl[g]==0).mean().round(2),'max',ctl[g].max(),'per full cover',(ctl[g].sum()/cov[g].sum()*tot).round(2))
if TG:
    print('TARGET leads',len(LD)); json.dump(LD,open(D+'f_leads_diff.json','w'))
    for l in LD: print(' ',l)
