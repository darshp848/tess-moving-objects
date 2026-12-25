import sys,json; sys.path.insert(0,'/tmp/w/second'); sys.argv=['x']
import measure2 as m, numpy as np
from multiprocessing import Pool
D=np.pi/180
E={e['id']:e for e in json.load(open('/tmp/w/second/list_1.json'))}
R={r['id']:r for r in json.load(open('/tmp/w/second/result_1.json'))}
def prep(i):
    s=m.Img(E[i]); s.prepare(); s.sigf=R[i]['flux5']/5; return s
def topix(s,ra,de):
    X,Y=s.pix(ra,de); t=s.tie; A=s.A(X,Y,t['o']); return s.pix(ra-A@t['cx']/3600/np.cos(de*D),de-A@t['cy']/3600)
def skyv(s,x,y):
    ra,de=s.world(x,y); A=s.A(x,y,s.tie['o']); d2=de+A@s.tie['cy']/3600; return ra+A@s.tie['cx']/3600/np.cos(de*D),d2
def subtract(ref):
    s=prep('decam-289928-N19'); r=prep(ref); x0,y0=s.px,s.py; R_=30
    ix,iy=int(x0),int(y0); Y,X=np.mgrid[iy-R_:iy+R_+1,ix-R_:ix+R_+1]
    ra,de=skyv(s,X.ravel(),Y.ravel()); U,V=topix(r,ra,de)
    im=m.map_coordinates(r.sub,[V,U],order=3).reshape(X.shape)*10**(-.4*(r.zp-s.zp))
    vr=(r.rms[int(V.mean()),int(U.mean())]*10**(-.4*(r.zp-s.zp)))**2
    sv=s.var.copy(); s.sub[Y,X]-=im; s.var=s.var+vr; s.sigf*=np.sqrt(np.median(s.var)/np.median(sv))
    p,_=s.scan(x0,y0,4/s.sc); res=[]
    for q in p[:3]:
        a=s.sky(q['x'],q['y']); w=s.nl(q['x'],q['y'],shape=True)
        rng=np.random.default_rng(3); e=[]; f=q['flux']
        for bx,by in s.blanks(x0,y0,700,150):
            YY,XX=np.mgrid[int(by)-s.R-3:int(by)+s.R+5,int(bx)-s.R-3:int(bx)+s.R+5]; old=s.sub[YY,XX].copy()
            s.sub[YY,XX]+=f*s.P(XX-bx,YY-by)+rng.normal(size=XX.shape)*np.sqrt(vr); z=s.nl(bx,by); e.append((z[0]-bx,z[1]-by)); s.sub[YY,XX]=old
        e=np.array(e); e=e[np.hypot(*e.T)<4]; res.append(dict(ra=a[0],dec=a[1],sn=q['sn'],mag=s.zp-2.5*np.log10(max(f,1)),err=[float(z) for z in e.std(0)*s.sc],n_planted=len(e),width=w[0],axis=w[1]))
    return 'subtract',ref,s.fwhm*s.sc,r.fwhm*r.sc,res
def width1(i):
    s=prep(i); o=R[i]['sources'][0]
    def wfit(x,y):
        X,Y,I,V=s.cut(x,y,s.R); sg=np.sqrt(np.median(V)); f=s.lin(x,y)[0]
        r=m.least_squares(lambda q:(q[0]*f*s.P(X-q[1],Y-q[2],np.exp(np.clip(q[4],-1.5,1.5)))+q[3]*sg-I)/np.sqrt(V),[1,x,y,0,0],method='lm',max_nfev=300); return float(np.exp(np.clip(r.x[4],-1.5,1.5)))
    w=wfit(o['x'],o['y']); rng=np.random.default_rng(7); Q=[]
    for bx,by in s.blanks(s.px,s.py,700,250,seed=9):
        YY,XX=np.mgrid[int(by)-s.R-3:int(by)+s.R+5,int(bx)-s.R-3:int(bx)+s.R+5]
        if YY.max()>=s.ny or XX.max()>=s.nx or YY.min()<0 or XX.min()<0: continue
        old=s.sub[YY,XX].copy(); t=o['flux']*s.P(XX-bx,YY-by); s.sub[YY,XX]+=t+rng.normal(size=XX.shape)*np.sqrt(np.maximum(t,0)/s.gain)
        try: Q.append(wfit(bx+rng.uniform(-.4,.4),by+rng.uniform(-.4,.4)))
        except ValueError: pass
        s.sub[YY,XX]=old
    ix,iy=int(round(o['x'])),int(round(o['y']))
    out=dict(id=i,width_scale_only=w,planted=[float(v) for v in np.percentile(Q,[2.5,16,50,84,97.5])],frac_narrower=float(np.mean(np.array(Q)<w)))
    if '862902' in i: out['stamp_sigma']=np.round((s.sub[iy-4:iy+5,ix-4:ix+5]/s.rms[iy,ix]).astype(float),1).tolist()
    return out
def edge(_):
    s=prep('decam-289587-N19'); x0,y0=R[s.id]['place_pix']; p,_=s.scan(x0,y0,3/s.sc,keep=True); s.bad[:]=False; out=[]
    for q in p[:2]:
        a=s.sky(q['x'],q['y']); w=s.nl(q['x'],q['y'],shape=True,keep=True); rng=np.random.default_rng(3); e=[]; F=[]; ed=s.ny-1-q['y']; B=s.blanks(x0,3300,700,200)
        for bx,by in B:   # same missing part of the box as at the edge
            save=s.ny; YY,XX=np.mgrid[int(by)-s.R-3:int(by)+s.R+5,int(bx)-s.R-3:int(bx)+s.R+5]; old=s.sub[YY,XX].copy()
            s.ny=int(round(by+ed))+1; F.append(s.lin(bx,by,keep=True)[0]); s.sub[YY,XX]+=q['flux']*s.P(XX-bx,YY-by); z=s.nl(bx,by,keep=True); e.append((z[0]-bx,z[1]-by)); s.sub[YY,XX]=old; s.ny=save
        e=np.array(e); k=np.hypot(*e.T)<5; F=np.array(F); F=F[np.isfinite(F)]
        out.append(dict(ra=a[0],dec=a[1],sn_trunc=s.lin(q['x'],q['y'],keep=True)[0]/np.std(F),mag=s.zp-2.5*np.log10(q['flux']),xy=[q['x'],q['y']],edge_px=ed,err=[float(v) for v in np.hypot(e[k].std(0)*s.sc,a[2])],lost=int((~k).sum()),width=w))
    return 'edge289587',out
def triple(_):
    S=[prep(i) for i in ['decam-286349-S5','decam-286350-S5','decam-286351-S5']]; ra0,de0=164.2040,-4.6960
    def comb(ra0,de0,v,n=16,st=.13):
        g=np.arange(-n,n+1)*st; M=np.zeros((len(g),len(g))); N=0
        for s,dt in zip(S,(-1,0,1)):
            k=10**(-.4*(s.zp-30)); w=1/(s.sigf*k); N+=w*w
            for a,dy in enumerate(g):
                X,Y=topix(s,ra0+(g+v*dt)/3600/np.cos(de0*D),np.full(len(g),de0+dy/3600))
                for b in range(len(g)): M[a,b]+=s.lin(X[b],Y[b])[0]*k*w*w
        M/=np.sqrt(N); a,b=np.unravel_index(np.nanargmax(M),M.shape); return dict(v=v,sn=float(M[a,b]),ra=ra0+g[b]/3600/np.cos(de0*D),dec=de0+g[a]/3600,mag=30-2.5*np.log10(M[a,b]/np.sqrt(N)))
    r=[comb(ra0,de0,v,8,.26) for v in (0,-.15,-.3,-.45,-.6)]
    c=[comb(ra0+d/3600,de0+q/3600,0,8,.26)['sn'] for d,q in ((30,0),(-30,0),(0,30),(0,-30),(30,30),(-30,30),(30,-30),(-30,-30))]
    return 'triple',r,'highest peaks in 8 control boxes',np.round(c,1).tolist()
def pairs(a):
    A,B=a; s=prep(B); c=np.load(f'/tmp/w/second/cache/{A}_cat.npy'); mg=R[A]['sources'][0]['mag'] if R[A]['sources'] else R[A]['mag5']-.7
    X,Y=topix(s,c[:,0],c[:,1]); k=(X>s.R)&(Y>s.R)&(X<s.nx-s.R)&(Y<s.ny-s.R); na=[]; n=0; deep=R[B]['mag5']
    Sx,Sy=np.meshgrid(np.linspace(20,2025,40),np.linspace(20,4070,80)); w=m.WCS(m.fits.open(E[A]['files'][0])[1].header); g=w.all_pix2world(np.c_[Sx.ravel(),Sy.ravel()],0)
    gx,gy=s.pix(g[:,0],g[:,1]); area=np.mean((gx>s.R)&(gy>s.R)&(gx<s.nx-s.R)&(gy<s.ny-s.R))*2005*4050*s.sc**2
    for j in np.where(k)[0]:
        q=c[j]
        if abs(q[3]-mg)>1 or not(.7<q[4]<1.4) or q[5]>1.6 or q[3]>deep: continue   # only where B reaches 5 sigma
        n+=1
        if s.codes(X[j],Y[j]): continue
        sn=max(s.lin(X[j]+u,Y[j]+v)[0]/s.sigf if np.hypot(u,v)<=4 else -9 for u in range(-4,5) for v in range(-4,5))
        if sn<3.5: na.append((round(float(q[0]),5),round(float(q[1]),5),round(float(q[2]),1),round(float(q[3]),2)))
    return 'pair',A,B,dict(ref_mag=mg,deep=deep,starlike_in_range=n,vanished=len(na),area_sqas=area,per_sqas=len(na)/area if area else None,where=na[:40])
def run(t):
    try: return t[0](t[1])
    except Exception: import traceback; return ('FAIL',str(t[1]),traceback.format_exc()[-500:])
N=lambda k:f'decam-{k}-N19'
T=[(subtract,N(289711)),(subtract,N(289885)),(edge,0),(triple,0)]+[(width1,i) for i in ['decam-862902-N3',N(289670),N(289629),N(289843),N(289711),N(289885),N(289797),'decam-193623-N20','decam-916609-S31','decam-960161-S26','decam-192832-S5']]+[(pairs,p) for p in [(N(289629),N(289843)),(N(289843),N(289629)),(N(289670),N(289843)),(N(289711),N(289843)),(N(289885),N(289670)),('decam-193623-N20','decam-192832-S5'),('decam-192832-S5','decam-193623-N20')]]
if __name__=='__main__':
    res=[]
    with Pool(2) as p:
        for r in p.imap(run,T): res.append(r); print(json.dumps(r,default=float),flush=True); json.dump(res,open('/tmp/w/second/extra_1.json','w'),default=float,indent=1)
    print('DONE')
