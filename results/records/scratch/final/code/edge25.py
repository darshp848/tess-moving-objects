import json,numpy as np; import m25; from m25 import A,B,K,T,D; from scipy.ndimage import gaussian_filter
rob=lambda v:1.48*np.median(abs(v-np.median(v))); rng=np.random.default_rng(250601)
r,F,P,R=B.one(K,T,204.161369,20.273472,None,True); I=json.load(open(D+'dat/inj.json'))[K]; xt,yt,f=r['x'],r['y'],F.f; zp=I['zp'][0]
# matched-filter flux at fixed places (PSF fit of flux and sky only, position fixed)
def fixed(x,y,FF=F,PP=P):
    d,v,X,Y=FF.cut(x,y); rr=np.hypot(B.yy,B.xx); g=(rr<1.6*FF.f)&(v>0); m=PP.at(x-X,y-Y)[g]
    if g.sum()<30: return np.nan,np.nan
    w=v[g]; M=np.c_[m,np.ones_like(m)]; C=np.linalg.inv(M.T@(M*w[:,None])); q=C@(M.T@(w*d[g])); return q[0],np.sqrt(C[0,0])
if __name__=='__main__':
    px,py=map(float,F.w.all_world2pix(204.161369,20.273472,0)); ox,oy=map(float,F.w.all_world2pix(204.1613443,20.2734523,0)); print('rule place',px,py,'own place',ox,oy,'found',xt,yt)
    q=fixed(px,py); print('flux at rule place S/N %.1f mag %.2f; own place S/N %.1f'%(q[0]/q[1],zp-2.5*np.log10(max(q[0],1)),(lambda z:z[0]/z[1])(fixed(ox,oy))))
    # best S/N within 0.5 arcsec, for the real place and for 50 shifted places at the same distance from the edge
    def best(x,y,rad=.5/.263):
        b=(-9,0,0)
        for dx in np.arange(-2,2.01,.25):
            for dy in np.arange(-2,2.01,.25):
                if np.hypot(dx,dy)<=rad: z=fixed(x+dx,y+dy); b=max(b,(z[0]/z[1],dx,dy,z[0]))
        return b
    b=best(px,py); print('best within 0.5": S/N %.2f at dx %.2f dy %.2f mag %.2f'%(b[0],b[1],b[2],zp-2.5*np.log10(b[3])))
    ys=[y for y in np.arange(60,4040,20) if abs(y-yt)>40]; ys=rng.permutation(ys); S=[];bl=[]
    for y in ys:
        c,_,_,_=F.cut(px,y,12)
        z=best(px,y); S.append(z[0])
        if len(S)==150: break
    S=np.array(S); print('shifted places, first 50: S/N>=5: %d, >=4: %d; largest'%((S[:50]>=5).sum(),(S[:50]>=4).sum()),np.sort(S[:50])[-5:].round(1),'all 150: >=5 %d, >=4 %d, above the real one %d'%((S>=5).sum(),(S>=4).sum(),(S>=b[0]).sum()))
    fx=np.array([fixed(px+rng.uniform(-6,6),y)[0]/fixed(px,y)[1] for y in np.arange(40,4050,9.) if abs(y-yt)>30]); fx=fx[np.isfinite(fx)]; sc=rob(fx); bl=(F.a[int(yt)-150:int(yt)+151,:]); print('blank flux scatter near the edge / formal error: %.2f (n %d), median %.2f'%(sc,len(fx),np.median(fx)))
    e=fixed(xt,yt)[1]; print('5-sigma limit at the place: r %.2f (formal), %.2f (edge scatter)'%(zp-2.5*np.log10(5*e),zp-2.5*np.log10(5*e*sc)))
    # added copies at the same edge distance, two brightnesses: found flux, S/N
    for mag in (22.2,22.3,zp-2.5*np.log10(r['flux'])):
        fl=10**(.4*(zp-mag)); J=[]
        for n in range(4000):
            if len(J)>=200: break
            xi,yi=px+rng.uniform(-6,6),rng.uniform(40,4050)
            if abs(yi-yt)<30: continue
            X,Y=int(np.floor(xi+.5)),int(np.floor(yi+.5)); h=B.H; c,iv,_,_=F.cut(xi,yi)
            if (iv<=0).any() or gaussian_filter(c,f/2.355)[h-5:h+6,h-5:h+6].max()*np.sqrt(4*np.pi)*f/2.355*np.sqrt(F.ivm)>4: continue
            mod=np.clip(P.at(xi-X,yi-Y),0,None)*fl; sl=np.s_[Y-h:Y+h+1,X-h:X+h+1]; sv=F.a[sl].copy(); F.a[sl]+=mod+rng.normal(size=mod.shape)*np.sqrt(mod/F.gain); s=rng.normal(size=2)*.4; a=A.wcen(F.a,~F.bad,xi+s[0],yi+s[1],f/2.355); q=B.psffit(F,P,xi+s[0],yi+s[1]); F.a[sl]=sv
            if a is None or q is None: J.append([np.nan]*6); continue
            J.append((a[0]-xi,a[1]-yi,q[0]-xi,q[1]-yi,q[2]/fl,q[2]/q[3]))
        J=np.array(J); g=np.isfinite(J[:,0]); L=J[g]; M=(L[:,:2]+L[:,2:4])/2*.263; print('copies r %.2f n %d lost %d: scatter mean A,B N %.3f E %.3f; A %.3f %.3f B %.3f %.3f; >0.3" in E: %.1f%%, >0.21" : %.1f%%; flux ratio %.2f +- %.2f; median S/N %.1f, S/N<4.7: %.0f%%, S/N<5: %.0f%%'%(mag,len(J),(~g).sum(),rob(M[:,0]),rob(M[:,1]),rob(L[:,0])*.263,rob(L[:,1])*.263,rob(L[:,2])*.263,rob(L[:,3])*.263,100*(abs(M[:,1])>.3).mean(),100*(abs(M[:,1])>.21).mean(),np.median(L[:,4]),rob(L[:,4]),np.median(L[:,5]),100*(L[:,5]<4.7).mean(),100*(L[:,5]<5).mean()),flush=True)
