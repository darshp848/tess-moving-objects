import re
src=open('vst.py').read(); head=src.split("F=sorted")[0]; exec(head); import pickle
z=np.load('vst_cube.npz'); A0,T_,sc,wd,ZP=z['A'],z['T'],z['sc'],z['wd'],float(z['ZP']); C0,X0,Y0,h=pickle.load(open('vst_wcs.pkl','rb')); hdr=WCS(fits.Header.fromstring(h))
def pix(r,d): u,v=hdr.all_world2pix(np.atleast_1d(r),np.atleast_1d(d),0); return np.c_[np.ones(len(u)),(u-X0)/1000,(v-2300-Y0)/1000]@C0
# predicted track of the median orbit in pixels, and motion
P=np.array([pix(*at(m,'paranal',1)[0])[0] for m in T_]); med=np.array([pix(*at(m,'paranal',300)[0])[0] for m in T_[[0,-1]]]); P=P+(med[0]-P[0]); tm=len(T_)//2; V=P-P[tm]; print('track px start, mid, end',P[0].round(1),P[tm].round(1),P[-1].round(1)); nf,ny,nx=A0.shape
def resid(A):
    B=A/sc[:,None,None]; M=np.nanmedian(B,0); R=B-M; ns=1.48*np.nanmedian(abs(R),axis=(1,2)); D=np.c_[wd**2-np.mean(wd**2),np.linspace(-1,1,nf)]; D-=D.mean(0); G=np.nan_to_num(np.clip(R,-4*ns[:,None,None],4*ns[:,None,None])); c=np.linalg.lstsq(D/ns[:,None],(G/ns[:,None,None]).reshape(nf,-1),rcond=None)[0]; R=R-(D@c).reshape(R.shape)
    sp=1.48*np.nanmedian(abs(R/ns[:,None,None]),0); sp=np.maximum(sp,.8); bad=~np.isfinite(R)|(M>np.nanpercentile(M,99.7))[None]; w=1/(ns[:,None,None]*sp[None])**2; w=np.where(bad,0,w); R=np.where(bad,0,np.clip(R,-6*ns[:,None,None]*sp,6*ns[:,None,None]*sp)); psi=[];phi=[]
    for f in range(nf):
        k=np.arange(-7,8); yy,xx=np.meshgrid(k,k,indexing='ij'); K=np.exp(-(xx**2+yy**2)/2/wd[f]**2); K/=K.sum(); psi.append(fftconvolve(R[f]*w[f],K,'same')); phi.append(np.clip(fftconvolve(w[f],K*K,'same'),0,None))
    return np.array(psi,'f4'),np.array(phi,'f4')
def track(psi,phi,Vv,xs,ys):
    """sums for mid places (ys, xs) and offsets Vv"""
    a=np.zeros((len(ys),len(xs)));b=a.copy();n=a.copy(); S=[]
    for f in range(nf):
        X=xs+Vv[f,0]; Y=ys+Vv[f,1]; YY,XX=np.meshgrid(Y,X,indexing='ij'); ins=(XX>1)&(XX<nx-2)&(YY>1)&(YY<ny-2); p=map_coordinates(psi[f],[YY,XX],order=1,cval=0)*ins; q=map_coordinates(phi[f],[YY,XX],order=1,cval=0)*ins; a+=p;b+=q;n+=q>.2*np.median(phi[f][phi[f]>0]); S.append((p,q))
    return a,b,n,S
if __name__=='__main__':
    psi,phi=resid(A0); xs=np.arange(P[tm,0]-516,min(P[tm,0]+516,nx+60),1.); ys=P[tm,1]+np.arange(-19,20,1.); print('searched mid x',xs[0].round(),xs[-1].round(),'rows',ys[0].round(),ys[-1].round())
    def run(Vv,dy=0.):
        a,b,n,S=track(psi,phi,Vv,xs,ys+dy); z=np.where((n>=12)&(b>0),a/np.sqrt(np.maximum(b,1e-12)),np.nan); return z,a,b,n,S
    z,a,b,n,S=run(V); mu=np.nanmedian(z); 
    # spread from the control rows
    ctl=[]; al=[]
    for dy in (47,94,141,188,235,-47,-94,-141,-188,-235): q=run(V,dy)[0]; ctl.append(('row %+.0f"'%(dy*.213),np.nanmax(q))); al.append(q[np.isfinite(q)])
    sd=1.48*np.median(abs(np.concatenate(al)-np.median(np.concatenate(al)))); mu=np.median(np.concatenate(al)); print('spread %.2f mean %.2f'%(sd,mu))
    for g in range(30,360,30): c,s=np.cos(np.radians(g)),np.sin(np.radians(g)); q=run(V@np.array([[c,s],[-s,c]]))[0]; ctl.append(('dir %d'%g,np.nanmax(q)))
    k=np.unravel_index(np.nanargmax(z),z.shape); prob=np.exp(-.5*((xs-P[tm,0])*.213/45)**2); cov=np.isfinite(z).mean(0); print('probability covered %.2f'%((prob*cov).sum()/np.exp(-.5*((np.arange(P[tm,0]-700,P[tm,0]+700)-P[tm,0])*.213/45)**2).sum()))
    pp=np.array([s[0][k] for s in S]);qq=np.array([s[1][k] for s in S]); us=np.where(qq>0)[0]; hh=np.array_split(us,2); print('BEST S/N %.2f at offset %.1f" east, %.1f" north; frames %d; halves'%((z[k]-mu)/sd,(xs[k[1]]-P[tm,0])*.213,(ys[k[0]]-P[tm,1])*.213,n[k]),[round(float(pp[u].sum()/np.sqrt(qq[u].sum())/sd),2) for u in hh],'largest frame share %.2f'%(pp.max()/pp.sum()),'g %.2f'%(ZP-2.5*np.log10(max(a[k]/b[k],1e-9))))
    zz=np.nan_to_num((z-mu)/sd,nan=-9); m=(zz==maximum_filter(zz,9)); o=np.argsort(-zz[m])[:6]; print('next peaks',[(round(float(zz[m][i]),2),round(float((xs[np.where(m)[1][i]]-P[tm,0])*.213),1),round(float((ys[np.where(m)[0][i]]-P[tm,1])*.213),1)) for i in o])
    print('controls',[(c,round(float((v-mu)/sd),2)) for c,v in ctl],'max %.2f'%max((v-mu)/sd for c,v in ctl))
    # depth
    rng=np.random.default_rng(4); cols=np.linspace(520,900,8); print('injections (into frames before subtraction, control rows)')
    for g in (23.,23.5,24.,24.5):
        A=A0.copy(); L=[]
        for j,c in enumerate(cols):
            y0=P[tm,1]+(-1)**j*(60+45*(j//2))+rng.uniform(-.5,.5); x0=c+rng.uniform(-.5,.5); L.append((x0,y0)); F_=10**(-.4*(g-ZP))
            for f in range(nf):
                X,Y=x0+V[f,0],y0+V[f,1]
                if not(8<X<nx-9): continue
                i,q=int(round(X)),int(round(Y)); yy,xx=np.mgrid[q-7:q+8,i-7:i+8]; K=np.exp(-((xx-X)**2+(yy-Y)**2)/2/wd[f]**2)/(2*np.pi*wd[f]**2); A[f,q-7:q+8,i-7:i+8]+=F_*sc[f]*K
        pi,ph=resid(A); r=[]
        for x0,y0 in L: a_,b_,n_,_=track(pi,ph,V,np.array([x0]),np.array([y0])); a1,b1,_,_=track(psi,phi,V,np.array([x0]),np.array([y0])); r.append((round(float((a_/np.sqrt(b_))[0,0]/sd),1),int(n_[0,0])))
        print('  g',g,'S/N, frames',r)
    np.savez('vz.npz',z=(z-mu)/sd,xs=xs,ys=ys,P=P)
