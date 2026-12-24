from pr5 import *; import det2; from scipy.ndimage import gaussian_filter,map_coordinates,maximum_filter
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ST_=.25
def grid(v,ra,de,half,filt):
    """S/N maps on a grid of offsets (E, N arcsec) about (ra, de)."""
    A,w,h=pix.ccd(v[0],v[1]); cd=np.cos(np.radians(de)); x,y=map(float,w.all_world2pix(ra,de,0)); r=int(half/.262*1.5)+60; y0,y1,x0,x1=max(0,int(y)-r),min(A.shape[0],int(y)+r),max(0,int(x)-r),min(A.shape[1],int(x)+r); sub=np.array(A[y0:y1,x0:x1]); sub=sub[:sub.shape[0]//4*4,:sub.shape[1]//4*4]; a,bad=det2.prep(sub); sg=pix.seeing(np.array(A,float)); out=[]; o=np.arange(-half,half+.01,ST_); E,N=np.meshgrid(o,o); e1=np.array([w.all_world2pix(ra+dx/3600/cd,de+dy/3600,0) for dx,dy in ((0,0),(100,0),(0,100))]); J=np.c_[e1[1]-e1[0],e1[2]-e1[0]]/100; X=x+J[0,0]*E+J[0,1]*N-x0; Y=y+J[1,0]*E+J[1,1]*N-y0; ok=(X>1)&(Y>1)&(X<a.shape[1]-2)&(Y<a.shape[0]-2)
    for f_ in filt:
        G=gaussian_filter(a,f_ or sg); G=G/(1.48*np.median(abs(G[~bad]-np.median(G[~bad])))); g=map_coordinates(G,[Y,X],order=1,mode='constant',cval=np.nan); g[~ok]=np.nan; b=map_coordinates(bad.astype(float),[Y,X],order=1,mode='constant',cval=1); g[b>.3]=np.nan; out.append(g)
    H=gaussian_filter(a,sg/2)/np.maximum(gaussian_filter(a,sg),1e-6); return o,out,map_coordinates(H,[Y,X],order=1,mode='constant',cval=0),sg
if __name__=='__main__':
    sel=sys.argv[1].split(','); f=load('free_8'); TT_=[t for t in T if any(t[0][4:].startswith(s) for s in sel)]; P,_=where(f,[t[1] for t in TT_],[l.site]*len(TT_)); 
    for t,(ra,de) in zip(TT_,P):
        V,w=ell(ra,de,.2); iv=np.linalg.inv(V); L=pix.lst(ra[0],de[0]); v=L.get(t[0]) or next((u for i,u in L.items() if A_(i,t[0])),None)
        if not v: print(t[0],'no pixels'); continue
        half=min(200,max(40,2.6*w[1]+10)); o,(g1,g2),H,sg=grid(v,ra[0],de[0],half,(None,1.2/.262)); E,N=np.meshgrid(o,o); q=iv[0,0]*E*E+2*iv[0,1]*E*N+iv[1,1]*N*N; ins=q<5.99; 
        oth=[]
        for i,u in sorted(L.items(),key=lambda z:'irzg'.find(z[1][2])):
            if i[4:10]==t[0][4:10] or len(oth)>=5: continue
            try: oth.append((i[4:10]+u[2],grid(u,ra[0],de[0],half,(None,))[1][0]))
            except Exception as x: pass
        ref=np.nanmax([maximum_filter(np.nan_to_num(m),5) for _,m in oth],0) if oth else np.zeros_like(g1); H0=np.median(H[(g1>25)&(g1<200)]) if ((g1>25)&(g1<200)).any() else 1.35
        print(t[0],t[2],v,'place %.5f %.5f axes %.1f x %.1f width %.2f px, off image or masked in ellipse %.2f, other nights %s'%(ra[0],de[0],w[1],w[0],sg,np.isnan(g1[ins]).mean(),[a for a,_ in oth]))
        for nm,g in (('star',g1),('1.2"',g2)):
            pk=(np.nan_to_num(g)==maximum_filter(np.nan_to_num(g),9))&(np.nan_to_num(g)>=3.8)&(q<9.2); 
            for a,b in sorted(zip(*np.where(pk)),key=lambda z:-g[z]): print('   %-5s E %.1f N %.1f chi2 %.1f S/N %.1f, other nights max %.1f, sharpness %.2f'%(nm,E[a,b],N[a,b],q[a,b],g[a,b],ref[a,b],H[a,b]/H0),'RA %.5f Dec %.5f'%(ra[0]+E[a,b]/3600/np.cos(np.radians(de[0])),de[0]+N[a,b]/3600),'<=== ' if ref[a,b]<3.5 and g[a,b]>=5 and q[a,b]<5.99 else '')
        np.savez(D11+'r5_'+t[0]+'.npz',o=o,g1=g1,g2=g2,ref=ref,H=H/H0,q=q,ra=ra[0],de=de[0]); sys.stdout.flush()
