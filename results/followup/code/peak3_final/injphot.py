"""Injection test and photometry. The star PSF of code B is added to the real image at blank places, at sub-pixel offsets, with the
object's flux and its photon noise. Both codes then measure it. The scatter is the centroid error used in the table."""
import sys,json,numpy as np; from measA import LIST,wcen,apphot,V2,D; import measB as B; from scipy.ndimage import map_coordinates
rng=np.random.default_rng(20261224); A=json.load(open(D+'dat/A.json')); out={}
rob=lambda v:1.48*np.median(abs(v-np.median(v)))
for k,ccd in LIST:
    if len(sys.argv)>1 and not any(a in k for a in sys.argv[1:]): continue
    v=V2[k]; F=B.Frame(ccd); r,F,P,R=B.one(k,ccd,v['ra_deg'],v['dec_deg'],F,True); f=F.f; sig=f/2.355; band=v['filter']; ok=~F.bad; xt,yt=r['x'],r['y']; fl=r['flux']
    # photometry against Legacy DR10 PSF stars in the same band
    L=json.load(open(D+f'dat/ls_{k}.json')); m=np.array([22.5-2.5*np.log10(max(B.fl(l['flux_'+band]),1e-3)) for l in L]); fr=np.array([B.fl(l['fracflux_'+band]) for l in L]); x,y=F.w.all_world2pix([B.fl(l['ra']) for l in L],[B.fl(l['dec']) for l in L],0,quiet=True); gr=np.array([-2.5*np.log10(max(B.fl(l['flux_g']),1e-3)/max(B.fl(l['flux_r']),1e-3)) for l in L]); Z=[]
    for i in np.where((m>16.8)&(m<20.5)&(fr<.05)&(x>25)&(x<2020)&(y>25)&(y<4068)&(gr<1.8))[0]:
        q=B.psffit(F,P,x[i],y[i]); w=wcen(F.a,ok,x[i],y[i],sig)
        if q is None or w is None or q[6]>5 or q[2]<=0 or np.hypot(q[0]-x[i],q[1]-y[i])>1.5: continue
        X,Y=int(x[i]),int(y[i]); 
        if F.bad[Y-4:Y+5,X-4:X+5].any(): continue
        a=apphot(F.a,w[0],w[1],w[2],f); 
        if a>0: Z.append((m[i]+2.5*np.log10(q[2]),m[i]+2.5*np.log10(a),gr[i],q[2]/q[3]))
    Z=np.array(Z); zp=[];zs=[];
    for c in (0,1):
        g=np.ones(len(Z),bool)
        for _ in range(6): md=np.median(Z[g,c]); s=rob(Z[g,c]); g=abs(Z[:,c]-md)<3*max(s,.01)
        zp.append(md); zs.append(s)
    w=wcen(F.a,ok,xt,yt,sig); wall=wcen(F.a,np.ones_like(ok),xt,yt,sig); fA=apphot(F.a,w[0],w[1],w[2],f); mB=zp[0]-2.5*np.log10(fl); mA=zp[1]-2.5*np.log10(fA)
    # injections
    I=[]; n=0; RR=700
    while len(I)<240 and n<6000:
        n+=1; xi,yi=xt+rng.uniform(-RR,RR),yt+rng.uniform(-RR,RR)
        if not(30<xi<2015 and 30<yi<4063) or np.hypot(xi-xt,yi-yt)<4*f: continue
        X,Y=int(round(xi)),int(round(yi)); h=B.H; c,iv,_,_=F.cut(xi,yi)
        if (iv<=0).sum()>8 or (iv[h-3:h+4,h-3:h+4]<=0).any(): continue
        from scipy.ndimage import gaussian_filter
        sm=gaussian_filter(c,sig); 
        if sm[h-5:h+6,h-5:h+6].max()*np.sqrt(4*np.pi)*sig*np.sqrt(F.ivm)>4.: continue   # a source is there
        mod=np.clip(P.at(xi-X,yi-Y),0,None)*fl; sv=F.a[Y-h:Y+h+1,X-h:X+h+1].copy(); F.a[Y-h:Y+h+1,X-h:X+h+1]+=mod+rng.normal(size=mod.shape)*np.sqrt(mod/F.gain); s0=rng.normal(size=2)*.3
        a=wcen(F.a,ok,xi+s0[0],yi+s0[1],sig); b=B.psffit(F,P,xi+s0[0],yi+s0[1]); fa=apphot(F.a,a[0],a[1],a[2],f) if a else np.nan; F.a[Y-h:Y+h+1,X-h:X+h+1]=sv
        if a is None or b is None: I.append([np.nan]*6); continue
        I.append((a[0]-xi,a[1]-yi,b[0]-xi,b[1]-yi,b[2]/fl,fa/fA))
    I=np.array(I); g=np.isfinite(I[:,0]); J=I[g]; M=(J[:,:2]+J[:,2:4])/2; p=.263
    # CCD x is north-south and y is east-west (checked with the WCS)
    cd=F.w.pixel_scale_matrix; east_is_y=abs(cd[0,1])>abs(cd[0,0]); e,no=(1,0) if east_is_y else (0,1)
    o=dict(inj_n=len(I),inj_lost=int((~g).sum()),inj_A=[rob(J[:,e])*p,rob(J[:,no])*p],inj_B=[rob(J[:,2+e])*p,rob(J[:,2+no])*p],inj_mean=[rob(M[:,e])*p,rob(M[:,no])*p],inj_bias=[float(np.median(M[:,e])*p),float(np.median(M[:,no])*p)],inj_AB=[rob(J[:,e]-J[:,2+e])*p,rob(J[:,no]-J[:,2+no])*p],magA=mA,magB=mB,emagA=1.0857*rob(J[:,5]),emagB=1.0857*rob(J[:,4]),fluxbias=float(np.median(J[:,4])),zp=zp,zp_scatter=zs,n_cal=len(Z),snr=1/rob(J[:,4]),fwhm_arcsec=f*p,mask_near=int(F.bad[int(yt)-6:int(yt)+7,int(xt)-6:int(xt)+7].sum()),wmask=(w[0]-wall[0],w[1]-wall[1]) if wall else None)
    out[k]=o; print(k,band,'inj %d lost %d A %.3f %.3f B %.3f %.3f mean %.3f %.3f bias %.3f %.3f A-B %.3f %.3f'%(o['inj_n'],o['inj_lost'],*o['inj_A'],*o['inj_B'],*o['inj_mean'],*o['inj_bias'],*o['inj_AB']),'mag A %.2f B %.2f err %.2f %.2f zp sc %.3f ncal %d S/N %.1f fluxbias %.2f mask %d'%(mA,mB,o['emagA'],o['emagB'],zs[0],len(Z),o['snr'],o['fluxbias'],o['mask_near']),flush=True)
    try: old=json.load(open(D+'dat/inj.json'))
    except Exception: old={}
    old[k]=o; json.dump(old,open(D+'dat/inj.json','w'),indent=1,default=float)
