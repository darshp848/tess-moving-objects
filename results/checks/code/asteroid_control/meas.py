"""Steps 3 and 4. The two codes of peak 3 (measA.py, measB.py) on known asteroids. Usage: meas.py WORKDIR KEY [KEY...]; one JSON per chip.
Changes against peak 3: colour of an asteroid (BP-RP 0.85, g-r 0.58) instead of the red object, and the trail:
 A: Gaussian window of variance sig^2 + L^2/12 for the asteroid only (window symmetric, so it settles on the middle of a uniform trail);
 B: the star shape of the chip averaged along the JPL motion during the exposure (21 steps, centred), then the same fit."""
import sys,json,os,numpy as np,warnings; warnings.filterwarnings('ignore'); W=sys.argv[1]; sys.path.insert(0,'/home/user/tess-moving-objects/results/followup/code/peak3_final')
import measA as A, measB as B; from scipy.ndimage import binary_dilation
A.D=B.D=W+'/'; A.C0=0.85; B.GR=0.58; wc0=A.wcen; LI=json.load(open(W+'/dat/list.json'))
class TP:   # trailed star shape
    def __init__(s,P,vx,vy): s.P,s.v=P,[(t*vx,t*vy) for t in np.linspace(-.5,.5,21)]
    def at(s,dx,dy): return np.mean([s.P.at(dx+a,dy+b) for a,b in s.v],0)
def sky(w,x,y,off,cd=None):
    r,d=w.all_pix2world(x,y,0); d=float(d)+off[1]/3600; return float(r)+off[0]/3600/np.cos(np.radians(d)),d
def chip(key):
    S=[o for o in LI if o['key']==key and not o['before']]; t=f"{S[0]['expnum']}-{S[0]['chip']}"; res=[]
    f=W+f'/dat/ls_{key}.json'; json.dump([l for l in json.load(open(W+f'/dat/lsall_{key}.json')) if l['type']=='PSF' and float(l['flux_r'])>5],open(f,'w'))
    dat=A.load(t); im,dq,iv,h0,h1=dat; ok=(dq==0)&(iv>0); F=B.Frame(t); P,o_,sn,r_,r0,nb=B.build(F); R=B.stars(F,P,key,o_,sn,r_,r0); f=F.f; sig=f/2.355; print(key,'fwhm',f,'psf stars',nb,'tie stars',len(R),'time header-list s',(F.mid-S[0]['mjd'])*86400,flush=True)
    for o in S:
        q=o['jpl']; cd=np.cos(np.radians(q['dec'][1])); X=[list(map(float,F.w.all_world2pix(q['ra'][i],q['dec'][i],0))) for i in range(3)]; vx,vy=X[2][0]-X[0][0],X[2][1]-X[0][1]; L=np.hypot(vx,vy); sg=np.sqrt(sig**2+L**2/12); Q=TP(P,vx,vy); rad=1.6*f+L/2
        e=dict(image=o['image'],name=o['name'],num=o['num'],chip=o['chip'],filter=o['filter'],V=q['V'],exptime=o['exptime'],trail_px=L,fwhm_px=f,mid_header=F.mid,mid_list=o['mjd'],reject=[])
        def run(i):
            """start at JPL place number i (1 middle, 2 half an exposure later)"""
            A.V2[key]=dict(ra_deg=q['ra'][i],dec_deg=q['dec'][i]); n=[0]
            def wc(im_,ok_,x,y,s,**k): n[0]+=1; return wc0(im_,ok_,x,y,sg if n[0]==1 else s,**k)
            A.wcen=wc
            try: a=A.solve(key,t,3,5000,data=dat)
            except Exception as x: a=None; e.setdefault('errA',[]).append(repr(x)[:120])
            A.wcen=wc0
            m=B.psffit(F,Q,X[i][0],X[i][1],rad=min(rad,B.H)) if 13<X[i][0]<2033 and 13<X[i][1]<4080 else None
            b=None
            if m is not None and max(abs(m[0]-X[i][0]),abs(m[1]-X[i][1]))<2.95:
                tt,nn=B.tie(F,R,m[0],m[1]); ra,de=sky(F.w,m[0],m[1],(tt[0][0],tt[1][0])); b=dict(ra=ra,dec=de,x=m[0],y=m[1],snr=m[2]/m[3],flux=m[2],chi2=m[6],tie_E=tt[0][1],tie_N=tt[1][1],color_E=tt[0][3],color_N=tt[1][3],n_gaia=nn)
            return a,b
        a,b=run(1); e.update(A=a,B=b)
        if a is None: e['reject'].append('A: no centroid')
        if b is None: e['reject'].append('B: no fit within 3 px')
        if a and b:
            if b['snr']<8: e['reject'].append('S/N')
            yy,xx=np.mgrid[:im.shape[0],:im.shape[1]]; y0,x0=int(b['y']),int(b['x']); s=np.s_[max(0,y0-25):y0+26,max(0,x0-25):x0+26]; tt=np.clip(((xx[s]-b['x'])*vx+(yy[s]-b['y'])*vy)/max(L,1e-6)**2,-.5,.5); d=np.hypot(xx[s]-b['x']-tt*vx,yy[s]-b['y']-tt*vy); e['flag_px']=int(((~ok)[s]&(d<f)).sum())
            if e['flag_px']: e['reject'].append('flagged pixels')
            # added copies at blank places: scatter and shift of both codes for this trail and brightness
            rng=np.random.default_rng(int(o['expnum'])); LS=json.load(open(W+f'/dat/lsall_{key}.json')); lx,ly=F.w.all_world2pix([float(l['ra']) for l in LS],[float(l['dec']) for l in LS],0,quiet=True); bad=binary_dilation(~ok,iterations=6); dd=[]; H=B.H; n=0
            sa=im; keepF=F.a
            while len(dd)<60 and n<3000:
                n+=1; px,py=rng.uniform(40,2005),rng.uniform(40,4050); 
                if np.hypot(lx-px,ly-py).min()<16 or bad[int(py)-16:int(py)+17,int(px)-16:int(px)+17].any() or np.hypot(px-b['x'],py-b['y'])<60: continue
                X0,Y0=int(np.floor(px+.5)),int(np.floor(py+.5)); g=Q.at(px-X0,py-Y0)*b['flux']; g=g+rng.normal(size=g.shape)*np.sqrt(np.clip(g,0,None)/F.gain); s=np.s_[Y0-H:Y0+H+1,X0-H:X0+H+1]; keep=sa[s].copy(); k2=F.a[s].copy(); sa[s]+=g; F.a[s]+=g
                j=rng.uniform(-.7,.7,2); ma=wc0(im,ok,px+j[0],py+j[1],sg); mb=B.psffit(F,Q,px+j[0],py+j[1],rad=min(rad,B.H)); sa[s]=keep; F.a[s]=k2
                if ma is None or mb is None: dd.append([np.nan]*4); continue
                dd.append([ma[0]-px,ma[1]-py,mb[0]-px,mb[1]-py])
            dd=np.array(dd)*.2627; J=np.array(F.w.pixel_scale_matrix)*3600/.2627; mean=(dd[:,:2]+dd[:,2:])/2@J.T; g=np.isfinite(mean[:,0]); rs=lambda v:1.48*np.median(abs(v-np.median(v)))
            e['inj']=dict(n=len(dd),lost=int((~g).sum()),scatter=[float(rs(mean[g,i])) for i in(0,1)],shift=[float(np.median(mean[g,i])) for i in(0,1)],shiftA=[float(np.nanmedian(dd[:,i])) for i in(0,1)],shiftB=[float(np.nanmedian(dd[:,i])) for i in(2,3)])
            a2,b2=run(2); e['late']=dict(A=[a2['ra'],a2['dec']] if a2 else None,B=[b2['ra'],b2['dec']] if b2 else None)
        res.append(e); print(' ',o['name'],'A',bool(a),'B',bool(b),'snr %.1f'%(b['snr'] if b else 0),e['reject'],flush=True)
    json.dump(res,open(W+f'/dat/res_{key}.json','w'),indent=1,default=float)
if __name__=='__main__':
    for k in sys.argv[2:]:
        try: chip(k)
        except Exception as x: import traceback; print(k,'ERROR',traceback.format_exc()[-600:],flush=True)
