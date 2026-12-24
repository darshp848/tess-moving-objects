import diff4 as d4; from diff4 import *; import det, pr5
IMG=[('ls-dr10','decam-970176-S3','i',59274.32833),('ls-dr10','decam-970419-N24','i',59275.28211)]
O=orbit.Orbits(S['bary'],S['jd'],2458500,2459300); P=[known.unit2sky(O.seen(nbody.tdb(m),np.asarray(l.site(nbody.tdb(m))))[0]) for _,_,_,m in IMG]; KE={}
def maps(inj=None,V=21.6):
    out=[]
    for n,((y_,cc,b,mj),(ra,de)) in enumerate(zip(IMG,P)):
        if n not in KE:
            A,w,_=pix.ccd(y_,cc); A=np.array(A,float); d=det2.detect(y_,cc); F=det.fixed(round(float(np.median(d['ra'])),2),round(float(np.median(d['dec'])),2),.17,cc); from scipy.spatial import cKDTree; o=F[(F[:,4]<21)&(F[:,4]>17)]; h_,i_=cKDTree(np.c_[o[:,0]*.857,o[:,1]]).query(np.c_[d['ra']*.857,d['dec']]); k=(h_*3600<.5)&(d['sn']>20); zp=np.median(o[i_[k],4]+2.5*np.log10(d['flux'][k])); print(cc,'zero point from',k.sum(),'stars; 5 sigma star depth i %.2f'%(zp-2.5*np.log10(5*np.median(d['sdmap']))),'place masked by? ',flush=True); x,y=map(float,w.all_world2pix(ra[0],de[0],0)); h=1000; b4=(max(0,int(x)-h),min(A.shape[1],int(x)+h),max(0,int(y)-h),min(A.shape[0],int(y)+h)); a=A[b4[2]:b4[3],b4[0]:b4[1]]; m=~np.isfinite(a)|(a<=0)|(a>40000); iy,ix=np.indices(a.shape); g=d['sn']>5
            for u,v,s in zip(d['x'][g]-b4[0],d['y'][g]-b4[2],d['sn'][g]):
                if -80<u<a.shape[1]+80 and -80<v<a.shape[0]+80: r=d['sig']*(2.2+1.0*np.log10(s/5)*2.2)+(0 if s<3000 else 25); k=int(r)+2; sl=np.s_[max(0,int(v)-k):max(0,int(v)+k),max(0,int(u)-k):max(0,int(u)+k)]; m[sl]|=(ix[sl]-u)**2+(iy[sl]-v)**2<r*r
            KE[n]=(a,m,w,b4,zp,d['sig'],ix,iy)
        a,m,w,b4,zp,sg,ix,iy=KE[n]; a=a.copy()
        if inj: j,s=inj; ux,uy=w.all_world2pix(ra[j],de[j],0); t=np.hypot(s/.262,sg); a+=10**(-.4*(V-.35-zp))*4*np.pi*sg**2/(2*np.pi*t*t)*np.exp(-((ix+b4[0]-ux)**2+(iy+b4[2]-uy)**2)/2/t**2)
        B=135; g1=np.array([[np.median(a[i:i+B,j:j+B][~m[i:i+B,j:j+B]]) if (~m[i:i+B,j:j+B]).sum()>1500 else np.nan for j in range(0,a.shape[1],B)] for i in range(0,a.shape[0],B)]); g1=np.where(np.isfinite(g1),g1,np.nanmedian(g1)); g1=median_filter(g1,3); bg=map_coordinates(g1,[(iy-B/2)/B,(ix-B/2)/B],order=1,mode='nearest'); s=np.where(m,0,a-bg); W=(~m).astype(float); Zs=[]
        for t in TS:
            tp=t/.262; num=gaussian_filter(s,tp)[::2,::2]; v=np.sqrt(np.maximum(gaussian_filter(W,tp/1.414)[::2,::2],1e-4)); den=gaussian_filter(W,tp)[::2,::2]; z=np.where(den>.35,num/v,np.nan); q=np.nanpercentile(z,[16,50,84]); z=(z-q[1])/((q[2]-q[0])/2); Zs.append(np.where(z>25,np.nan,z))
        out.append((Zs,w,b4[0],b4[2],ra,de))
    return out
if __name__=='__main__':
    a,t,j,I,al=score(maps()); print('real: best %.1f, filter %.1f arcsec, nights %s, per filter %s; controls median %.1f 99%% %.1f max %.1f; p %.3f'%(a[0],t,I,al,np.median(a[1:]),np.percentile(a[1:],99),a[1:].max(),(1+(a[1:]>=a[0]).sum())/len(a)),[(round(float(p[0][j]),5),round(float(p[1][j]),5)) for p in P],flush=True)
    for s in (1.,2.,4.,6.):
        for j in (5,50,500): b,t,jj,I,al=score(maps((j,s))); print('  injected V 21.6, sigma %.0f arcsec, orbit %d: %.1f %s per filter %s'%(s,j,b[0],I,al),flush=True)
