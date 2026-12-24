"""TEST E, second version. ext2.py IMAGE CHIP BAND"""
import sys,json,gc,os; from orb import *; import dec,det; from scipy.ndimage import gaussian_filter,binary_dilation,median_filter,zoom
im,chip,band=sys.argv[1:4]; q=[x for x in json.load(open(D+'out/pred_cloud2.json')) if x['image']==im][0]; cv=np.array(q['cov']); iv=np.linalg.inv(cv); r0,d0=q['ra'],q['dec']; B=4; ps=.262*B; f0=D+f'out/bin_{im}_{chip}.npz'
if not os.path.exists(f0):
    from dlook import zpc,cat
    k=cat(chip); z=zpc(chip,r0,d0,band); a,w,h=dec.load(chip); a=a.astype('f4'); H,W=[(v//B)*B for v in a.shape]; bad=~np.isfinite(a)|(a==0); m1=binary_dilation(k['sn']>4,iterations=6)
    for p in k['P']:
        mg=z['zp']-2.5*np.log10(p['flux'])
        if mg<18: R_=(4+3*(18-mg))/.262; x0,x1,y0,y1=[int(v) for v in (max(0,p['x']-R_),p['x']+R_+1,max(0,p['y']-R_),p['y']+R_+1)]; Y_,X_=np.ogrid[y0:min(y1,a.shape[0]),x0:min(x1,a.shape[1])]; m1[y0:y1,x0:x1]|=np.hypot(X_-p['x'],Y_-p['y'])<R_
    m1|=bad; a[m1]=0; g=(~m1)[:H,:W].reshape(H//B,B,W//B,B).sum((1,3)).astype('f4'); f=a[:H,:W].reshape(H//B,B,W//B,B).sum((1,3)).astype('f4'); yy,xx=np.indices(g.shape); ra,de=w.all_pix2world(xx.ravel()*B+1.5,yy.ravel()*B+1.5,0); E,N=det.off(ra,de,r0,d0); np.savez(f0,f=f,g=g,E=E.reshape(g.shape).astype('f4'),N=N.reshape(g.shape).astype('f4'),z=json.dumps(z),fw=k['fw']*.262); del k,a,m1; gc.collect()
Z=np.load(f0); f,g,E,N=[Z[k] for k in 'fgEN']; z=json.loads(str(Z['z'])); good=g>8; v0=np.where(good,f/np.maximum(g,1),0); H,W=v0.shape; e_=int(15/ps); good[:e_]=good[-e_:]=False; good[:,:e_]=good[:,-e_:]=False
chi=iv[0,0]*E*E+2*iv[0,1]*E*N+iv[1,1]*N*N; ins=chi<5.99; rng=np.random.default_rng(3); J,I=np.where(ins)
def run(add=None):
    v=v0 if add is None else v0+add; b=10; h,w_=H//b,W//b; q_=np.where(good,v,np.nan)[:h*b,:w_*b].reshape(h,b,w_,b); import warnings; warnings.filterwarnings('ignore'); bl=np.nanmedian(q_,axis=(1,3)); bl=np.where(np.isfinite(bl),bl,np.nanmedian(bl)); bl=median_filter(bl,11,mode='nearest'); from scipy.ndimage import map_coordinates; yy,xx=np.indices(v.shape); bg=map_coordinates(bl,[(yy-4.5)/b,(xx-4.5)/b],order=1,mode='nearest'); u=np.where(good,(v-bg)*B*B,0); out={}
    for fw in (3,6,12,20):
        sg=fw/2.355/ps; a_=gaussian_filter(u,sg); b_=gaussian_filter(good.astype(float),sg); G=np.where(b_>.4,a_/np.maximum(b_,1e-3),np.nan); G-=np.nanmedian(G); out[fw]=G
    return out
M=run(); sd={fw:1.48*np.nanmedian(abs(G)) for fw,G in M.items()}; print(im,chip,band,'zp %.2f'%z['zp'],'region on chip %.2f, after mask and edge %.2f'%(ins.sum()*ps*ps/(np.pi*5.99*np.sqrt(np.linalg.det(cv))),(ins&good).sum()/max(ins.sum(),1))); res=dict(image=im,chip=chip,band=band); thr={}
for fw,G in M.items():
    S=G/sd[fw]; T=np.where(ins&good,S,np.nan); best=np.nanmax(T); jb,ib=np.unravel_index(np.nanargmax(T),S.shape); sh=[]; t=0; Sg=np.where(good,S,np.nan)
    while len(sh)<60 and t<6000:
        t+=1; j,i=J+rng.integers(-H,H),I+rng.integers(-W,W); u=(j>=0)&(j<H)&(i>=0)&(i<W)
        if u.mean()<.6 or (chi[j[u],i[u]]<5.99).mean()>.1: continue
        sh.append(np.nanmax(Sg[j[u],i[u]]))
    sh=np.sort(sh); thr[fw]=max(5,sh[-3]) if len(sh)>=20 else max(5,np.nanpercentile(Sg,99.99)); print('  FWHM %2d: best S/N in region %.1f at E %.0f N %.0f; %d shifted: median %.1f, third %.1f, %d at least as large'%(fw,best,E[jb,ib],N[jb,ib],len(sh),np.median(sh) if len(sh) else np.nan,sh[-3] if len(sh)>2 else np.nan,(sh>=best).sum())); res[fw]=dict(best=float(best),n=len(sh),ge=int((sh>=best).sum()),third=float(sh[-3]) if len(sh)>2 else None)
yy,xx=np.indices((61,61))-30.; r=np.hypot(yy,xx)*ps; shp={}
for n_,s in (('gauss12',12),('gauss20',20)): k=np.exp(-r**2/2/(s/2.355)**2); shp[n_]=k/k.sum()
k=np.where(r<25,1/np.maximum(r,.4),0); k=gaussian_filter(k,float(Z['fw'])/2.355/ps); shp['coma25']=k/k.sum()
for n_,k in shp.items():
    rec={}
    for mag in (20.,20.5,21.,21.5,22.):
        P=[]
        for _ in range(3000):
            j,i=rng.integers(32,H-32),rng.integers(32,W-32)
            if ins[j,i] or not good[j,i] or any(np.hypot(j-a_,i-b_)<75 for a_,b_ in P): continue
            P.append((j,i))
            if len(P)>=30: break
        add=np.zeros_like(v0); 
        for j,i in P: add[j-30:j+31,i-30:i+31]+=k*10**(.4*(z['zp']-mag))/B/B
        O=run(np.where(good,add,0)); s={fw:np.array([np.nanmax((O[fw]/sd[fw])[j-4:j+5,i-4:i+5]) for j,i in P]) for fw in O}; hit=np.any([s[fw]>thr[fw] for fw in s],0); ex=np.any([s[fw]>res[fw]['best'] for fw in s],0); rec[mag]=(round(float(hit.mean()),2),round(float(ex.mean()),2),[round(float(np.median(s[fw])),1) for fw in s])
    print('  injected',n_,band,{m:v for m,v in rec.items()},'(share passing, share brighter than the best value in the region, median S/N at 3 6 12 20)'); res[n_]=rec
json.dump(res,open(D+f'out/ext2_{im}_{chip}.json','w'),default=float)
