"""Same PSF fluxes tied to Pan-STARRS1 DR2 mean PSF magnitudes, stars of similar colour (PS1 g-r 0.70 to 1.20) on the same chip."""
import json,numpy as np; import measB as B; from measA import LIST,V2,D
LIST=LIST+[('250601_032153','1392531-S19')]; V2['250601_032153']=dict(filter='r'); BJ=json.load(open(D+'dat/B.json')); I=json.load(open(D+'dat/inj.json')); out={}; rob=lambda v:1.48*np.median(abs(v-np.median(v)))
for k,t in LIST:
    b=V2[k]['filter']; F=B.Frame(t); P,*_=B.build(F); L=json.load(open(D+f'dat/ps_{k}.json')); n=lambda c:np.array([B.fl(l[c]) for l in L]); m,e,K,g,r,N=n(b+'MeanPSFMag'),n(b+'MeanPSFMagErr'),n('rMeanKronMag'),n('gMeanPSFMag'),n('rMeanPSFMag'),n(b+'MeanPSFMagNpt'); ra,de=n('raMean'),n('decMean'); x,y=F.w.all_world2pix(ra,de,0,quiet=True)
    ok=(m>15.5)&(m<20.8)&(e>0)&(e<.05)&(abs(r-K)<.08)&(N>=4)&(g>0)&(x>25)&(x<2020)&(y>25)&(y<4068); Z=[]
    for i in np.where(ok&(g-r>.2)&(g-r<1.6))[0]:
        d=np.hypot(x-x[i],y-y[i]); d[i]=99
        if (d<3*F.f).any(): continue
        q=B.psffit(F,P,x[i],y[i])
        if q is None or q[6]>5 or q[2]<=0 or q[2]/q[3]<20 or np.hypot(q[0]-x[i],q[1]-y[i])>1.5: continue
        X,Y=int(x[i]),int(y[i])
        if F.bad[Y-4:Y+5,X-4:X+5].any() or F.a[Y-4:Y+5,X-4:X+5].max()>.7*F.sat: continue
        Z.append((m[i]+2.5*np.log10(q[2]),g[i]-r[i]))
    Z=np.array(Z); s=(Z[:,1]>.70)&(Z[:,1]<1.20); z=Z[s,0]; u=np.ones(len(z),bool)
    for _ in range(6): md=np.median(z[u]); sc=max(rob(z[u]),.008); u=abs(z-md)<3*sc
    al=np.polyfit(Z[:,1]-.95,Z[:,0],1); al=np.polyfit((Z[:,1]-.95)[abs(Z[:,0]-np.polyval(al,Z[:,1]-.95))<.08],Z[:,0][abs(Z[:,0]-np.polyval(al,Z[:,1]-.95))<.08],1)
    zp=np.median(z[u]); mag=zp-2.5*np.log10(BJ[k]['flux']); er=np.sqrt(I[k]['emagB']**2+(1.25*sc/np.sqrt(u.sum()))**2+.02**2)
    out[k]=dict(mag=round(float(mag),2),mag_err=round(float(er),2),band_code='P'+b,ps1_stars=int(u.sum()),ps1_star_scatter=round(float(sc),3),check_mag_colour_fit=round(float(al[1]-2.5*np.log10(BJ[k]['flux'])),2),n_colour_fit=len(Z),slope=round(float(al[0]),3)); print(k,out[k],'DECam system %.2f'%I[k]['magB'],flush=True)
json.dump(out,open(D+'dat/psmag.json','w'),indent=1)
