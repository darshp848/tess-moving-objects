from pr3 import *; import pix,det2; from scipy.ndimage import gaussian_filter,map_coordinates,median_filter,zoom; pix.D=D11+'img/'
f=load('free_8'); ND=3000; use=[0,1,3]; S=orbit.pack(f['fr'],draws(f,ND),np.zeros(1)); O=orbit.Orbits(S['bary'],S['jd'],2458500,2458700); P=[known.unit2sky(O.seen(nbody.tdb(EXP[n][1]),np.asarray(l.site(nbody.tdb(EXP[n][1]))))[0]) for n in use]
TS=(2.,3.5,5.); M=[]; ZP={'g':None,'i':None,'z':None}; CCD={0:('ls-dr11','decam-823604-S26'),1:('ls-dr10','decam-828232-N31'),3:('ls-dr11','decam-873502-S21')}
Q0=pickle.load(open(D11+'det_all.pkl','rb')); COL=dict(g=.45,i=-.35,z=-.45); off=np.array([[0,0]]+[[r*np.cos(t),r*np.sin(t)] for r,t in zip(np.random.default_rng(2).uniform(40,180,300),np.random.default_rng(3).uniform(0,2*np.pi,300))])
def maps(inj=None):
    out=[]
    for n,(ra,de) in zip(use,P):
        y_,cc=CCD[n]; b=EXP[n][2]; A,w,_=pix.ccd(y_,cc); x,y=map(float,w.all_world2pix(ra[0],de[0],0)); ny,nx=A.shape; h=1100; x0,x1,y0,y1=max(0,int(x)-h),min(nx,int(x)+h),max(0,int(y)-h),min(ny,int(y)+h); a=np.array(A[y0:y1,x0:x1],float); F=np.load(D11+f'fix_{cc}.npy'); fx,fy=w.all_world2pix(F[:,0],F[:,1],0); iy,ix=np.indices(a.shape); mg=np.min(F[:,2:],1); bad=~np.isfinite(a)|(a<=0)
        zp=26.045 if b=='z' else np.nanmedian(Q0[('X',EXP[n][0],cc)]['mag']+2.5*np.log10(Q0[('X',EXP[n][0],cc)]['sn']*Q0[('X',EXP[n][0],cc)]['sd'])); sg=Q0[('X',EXP[n][0],cc)]['sig']; tot=10**(-.4*(21.3+COL[b]-zp))*4*np.pi*sg**2     # flux of a star is 4 pi sg^2 times the smoothed peak
        if inj:
            j,s=inj; ux,uy=w.all_world2pix(ra[j],de[j],0); t=np.hypot(s/.262,sg); a+=tot/(2*np.pi*t*t)*np.exp(-((ix+x0-ux)**2+(iy+y0-uy)**2)/2/t**2)
        if n not in MC:
            m=bad.copy()
            for u,v,g_ in zip(fx-x0,fy-y0,mg):
                if -60<u<a.shape[1]+60 and -60<v<a.shape[0]+60:
                    r=3+sg*1.6+max(0,(22.5-g_))*sg*1.15; k=int(r)+2; sl=np.s_[max(0,int(v)-k):max(0,int(v)+k),max(0,int(u)-k):max(0,int(u)+k)]; m[sl]|=(ix[sl]-u)**2+(iy[sl]-v)**2<r*r
            d=det2.detect(y_,cc,F=F,sg=sg); cr=(d['near']>.6)&((d['sharp']>1.2)|(d['sn']>12))
            for u,v in zip(d['x'][cr]-x0,d['y'][cr]-y0):
                if -5<u<a.shape[1]+5 and -5<v<a.shape[0]+5: sl=np.s_[max(0,int(v)-8):int(v)+9,max(0,int(u)-8):int(u)+9]; m[sl]|=(ix[sl]-u)**2+(iy[sl]-v)**2<49
            MC[n]=m
        m=MC[n]; B=135; g1=np.array([[np.median(a[i:i+B,j:j+B][~m[i:i+B,j:j+B]]) if (~m[i:i+B,j:j+B]).sum()>1500 else np.nan for j in range(0,a.shape[1],B)] for i in range(0,a.shape[0],B)]); g1=np.where(np.isfinite(g1),g1,np.nanmedian(g1)); g1=median_filter(g1,3); yy=(iy-B/2)/B; xx=(ix-B/2)/B; bg=map_coordinates(g1,[yy,xx],order=1,mode='nearest'); s=np.where(m,0,a-bg); W=(~m).astype(float); Zs=[]
        for t in TS:
            tp=t/.262; k=8; num=gaussian_filter(s,tp)[::2,::2]; v=np.sqrt(np.maximum(gaussian_filter(W,tp/1.414)[::2,::2],1e-4)); den=gaussian_filter(W,tp)[::2,::2]; z=np.where(den>.35,num/v,np.nan); q=np.nanpercentile(z,[16,50,84]); z=(z-q[1])/((q[2]-q[0])/2); Zs.append(np.where(z>9,np.nan,z))
        out.append((Zs,w,x0,y0,ra,de))
    return out
MC={}
def score(mp):
    best=[]
    for q in range(len(TS)):
        T=np.zeros((len(off),ND+1)); N=np.zeros_like(T); I=[]
        for Zs,w,x0,y0,ra,de in mp:
            z=Zs[q]; cd=np.cos(np.radians(de[0])); e1=np.array([w.all_world2pix(ra[0]+dx/3600/cd,de[0]+dy/3600,0) for dx,dy in ((0,0),(100,0),(0,100))]); J=np.c_[e1[1]-e1[0],e1[2]-e1[0]]/100; X=np.array(w.all_world2pix(ra,de,0)); v=[]
            for o in off:
                p=X+(J@o)[:,None]; xi=np.rint((p[0]-x0)/2).astype(int); yi=np.rint((p[1]-y0)/2).astype(int); ok=(xi>=0)&(yi>=0)&(xi<z.shape[1])&(yi<z.shape[0]); r=np.full(ND+1,np.nan); r[ok]=z[yi[ok],xi[ok]]; v.append(r)
            v=np.array(v); I.append(v[0]); g=np.isfinite(v); T+=np.where(g,v,0); N+=g
        st=np.where(N>=2,T/np.sqrt(np.maximum(N,1)),-9); j=st[0].argmax(); best.append((st.max(1),j,[round(float(u[j]),1) for u in I]))
    a=np.max([b[0] for b in best],0); q=int(np.argmax([b[0][0] for b in best])); return a,TS[q],best[q][1],best[q][2],[round(float(b[0][0]),1) for b in best]
if __name__=='__main__':
    a,t,j,I,al=score(maps()); print('real: best %.1f with filter %.1f arcsec, images g i z %s, per filter %s; controls median %.1f 99%% %.1f max %.1f; p %.3f'%(a[0],t,I,al,np.median(a[1:]),np.percentile(a[1:],99),a[1:].max(),(1+(a[1:]>=a[0]).sum())/len(a)),[(round(float(p[0][j]),5),round(float(p[1][j]),5)) for p in P],flush=True)
    for s in (2.,4.,6.):
        for j in (5,50,500):
            b,t,jj,I,al=score(maps((j,s))); print('  injected V 21.3, sigma %.0f arcsec, orbit %d: %.1f %s'%(s,j,b[0],I),flush=True)
