# One night: filter, shift-and-stack along the predicted motion, peaks, cuts R1-R5,R7, controls, injections.
import sys, os, json, numpy as np
from scipy import ndimage
from lib import *
HALF=340   # band half height in px
def process(obj,night,ents,inj=None,real=None,fixed=False):
    ents=sorted([e for e in ents if os.path.exists(e['image']) and os.path.exists(e['mask'])],key=lambda e:e['jd_mid_utc'])
    Ds=[load(e) for e in ents]
    # one cut per exposure: the same exposure can be listed in two overlapping skycells (same photons, not independent)
    grp={}
    for D,e in zip(Ds,ents):
        t=np.array(D['w'].all_world2pix(e['ra'],e['dec'],0),float); a,b=int(round(t[1])),int(round(t[0]))
        D['ngood_t']=int(D['good'][max(0,a-40):a+41,max(0,b-40):b+41].sum())
        grp.setdefault(e['image'].split('.wrp.')[1].split('.cut')[0],[]).append((D,e))
    pick=[max(v,key=lambda q:(q[0]['ngood_t'],q[0]['img'].size)) for v in grp.values()]
    ndup=len(Ds)-len(pick); Ds=[p[0] for p in pick]; ents=[p[1] for p in pick]
    j=int(np.argmax([D['ngood_t']*1e9+D['img'].size for D in Ds]))   # reference = largest cut (ties: earliest)
    Ds=[Ds[j]]+Ds[:j]+Ds[j+1:]; ents=[ents[j]]+ents[:j]+ents[j+1:]
    ref=Ds[0]; e0=ents[0]
    T0=np.array(ref['w'].all_world2pix(e0['ra'],e0['dec'],0),float)
    ny,nx=ref['img'].shape
    y0=int(max(0,min(max(0,ny-2*HALF),round(T0[1])-HALF))); y1=min(ny,y0+2*HALF)
    semi,evec=ellipse(e0['cov_arcsec2'])
    W=[]; fws=[]
    for D in Ds:
        if real is None:
            st=stars(D); D['st']=st
            fw=float(np.percentile(st[:,2],40)) if len(st)>=5 else np.nan
        else: fw=real['warps'][len(fws)]['fwhm_px']
        fws.append(fw)
    med=np.nanmedian(fws) if np.isfinite(fws).any() else 5.0
    fws=[f if np.isfinite(f) else float(med) for f in fws]
    fwn=float(np.mean(fws))
    num=np.zeros((y1-y0,nx)); den=np.zeros_like(num); nuse=np.zeros_like(num)
    As=[];Ss=[];Cs=[]
    for i,(D,e) in enumerate(zip(Ds,ents)):
        t=np.array(D['w'].all_world2pix(e['ra'],e['dec'],0),float)
        T=np.array(ref['w'].all_world2pix(e['ra'],e['dec'],0),float)
        fexp=10**(-0.4*(PRED[obj][e['filter']]-D['zp']))
        D['t']=t; D['T']=T; D['fexp']=fexp; D['fw']=fws[i]
        if inj is not None:
            inject(D,inj['x']-T0[0]+t[0],inj['y']-T0[1]+t[1],inj['A']*fexp,fws[i])
        flux,err,cov,sc=mf(D,fws[i])
        sh=(T0[1]-t[1],T0[0]-t[0]) if not fixed else (T[1]-t[1],T[0]-t[0])   # fixed: sky-fixed stack, used by motion.py only
        tr=lambda arr,cv: ndimage.affine_transform(arr,np.eye(2),offset=(-sh[0],-sh[1]),output_shape=(ny,nx),order=1,cval=cv)[y0:y1]
        a=tr(flux/fexp,0.0); s=tr(np.minimum(err/fexp,1e30),1e30); c=tr(cov,0.0)
        ok=(c>=0.7)&np.isfinite(s)&(s<1e20)&(s>0)
        iv=np.where(ok,1/np.where(ok,s,1)**2,0.0)
        num+=a*iv; den+=iv; nuse+=ok
        As.append(a);Ss.append(s);Cs.append(ok)
        W.append(dict(file=os.path.basename(e['image']),filter=e['filter'],jd=e['jd_mid_utc'],fwhm_px=fws[i],nstar=int(len(D.get('st',[]))),
                      sig_pix=float(D['sig']),mf_scale=float(sc),zp=float(D['zp']),linear_header=bool(D['lin']),exptime=float(D['exptime']),
                      t=t.tolist(),T=T.tolist(),crpix=[float(D['h']['CRPIX1']),float(D['h']['CRPIX2'])],
                      cell=e['image'].split('skycell.')[1][:8]))
    A=np.where(den>0,num/np.maximum(den,1e-30),0.0); SN=np.where(den>0,num/np.sqrt(np.maximum(den,1e-30)),0.0)
    def feat(py,px):
        r=dict(px=float(px),py=float(py+y0),sn=float(SN[py,px]))
        n=int(np.ceil(1.5*fwn))
        if py<n or px<n or py>=A.shape[0]-n or px>=nx-n: r['ok']=False; r['why']='edge'; return r
        p=fitg0(A[py-n:py+n+1,px-n:px+n+1],s0=fwn/2.3548*1.414)
        if p is None or abs(p[1])>2 or abs(p[2])>2: fx,fy,fwm=float(px),float(py),np.nan
        else: fx,fy,fwm=px+p[1],py+p[2],2.3548*abs(p[3])
        r.update(x=float(fx),y=float(fy+y0),dE=float(-(fx-T0[0])*PX),dN=float((fy+y0-T0[1])*PX),fw_map=float(fwm),A=float(A[py,px]))
        used=[bool(C[py,px]) for C in Cs]; ai=np.array([a[py,px] for a in As]); si=np.array([s[py,px] for s in Ss])
        u=np.array(used); r['n_used']=int(u.sum()); r['used']=used
        r['a_i']=[float(v) for v in ai]; r['s_i']=[float(v) if v<1e20 else None for v in si]
        r3a=np.isfinite(fwm) and (1.166*fwn<=fwm<=2.06*fwn)
        fr=[]
        for D in Ds:
            xx=int(round(px-T0[0]+D['t'][0])); yy=int(round(py+y0-T0[1]+D['t'][1])); P=kern(D['fw']); k=P.shape[0]//2
            if yy<k or xx<k or yy>=D['img'].shape[0]-k or xx>=D['img'].shape[1]-k: fr.append(0.0); continue
            st=D['img'][yy-k:yy+k+1,xx-k:xx+k+1]*P; tot=st.sum(); fr.append(float(st.max()/tot) if tot>0 else 1.0)
        wgt=np.where(u,ai/np.where(u,si,1)**2,0.0); tot=wgt.sum()
        r['pixfrac']=float(max(f*w for f,w in zip(fr,wgt))/tot) if tot>0 else 1.0
        r3=bool(r3a and r['pixfrac']<0.5)
        r5=True; r['pull_max']=0.0; r['sn_drop']=None
        if u.sum()>=2:
            pulls=(ai[u]-A[py,px])/si[u]; r['pull_max']=float(np.abs(pulls).max())
            j=np.argmax(np.where(u,ai/np.where(u,si,1),-1e9)); v=u.copy(); v[j]=False
            sn2=(ai[v]/si[v]**2).sum()/np.sqrt((1/si[v]**2).sum()); r['sn_drop']=float(sn2)
            r5=bool(r['pull_max']<=3.5 and sn2>=2.5)
        r7=bool(A[py,px]<=2.512)
        r.update(R3=r3,R4=bool(u.sum()>=1),R5=r5,R7=r7,single=bool(u.sum()==1)); r['ok']=bool(r3 and r['R4'] and r5 and r7)
        r['mag_minus_pred']=float(-2.5*np.log10(max(A[py,px],1e-9)))
        return r
    mx=(SN==ndimage.maximum_filter(SN,9))&(SN>=5.0)
    ys,xs=np.nonzero(mx)
    out=dict(object=obj,night=night,nwarp=len(Ds),n_duplicate_cuts_dropped=ndup,filters=''.join(e['filter'] for e in ents),warps=W,T0=T0.tolist(),y0=y0,y1=y1,
             semi_arcsec=semi.tolist(),evec=evec.tolist(),seeing_arcsec=fwn*PX)
    return out,dict(A=A,SN=SN,den=den,nuse=nuse,ys=ys,xs=xs,feat=feat,T0=T0,y0=y0,semi=semi,evec=evec,Ds=Ds,nx=nx)
def night(obj,nt,ents):
    out,S=process(obj,nt,ents)
    T0,y0,semi,evec,SN,A=S['T0'],S['y0'],S['semi'],S['evec'],S['SN'],S['A']
    out['all_linear']=all(w['linear_header'] for w in out['warps'])
    for D,w in zip(S['Ds'],out['warps']):
        st=D['st']; 
        if len(st):
            ra,de=D['w'].all_pix2world(st[:,0],st[:,1],0)
            w['stars']=[[float(a),float(b),float(c),float(d)] for a,b,c,d in zip(ra,de,st[:,3],st[:,2])]
        else: w['stars']=[]
    # control grid
    bx=abs(semi[0]*evec[0,0])+abs(semi[1]*evec[0,1]); by=abs(semi[0]*evec[1,0])+abs(semi[1]*evec[1,1])  # half extents E,N arcsec
    bx=max(bx,np.sqrt((semi[0]*evec[0,0])**2+(semi[1]*evec[0,1])**2)); by=max(by,np.sqrt((semi[0]*evec[1,0])**2+(semi[1]*evec[1,1])**2))
    sx=(2*bx+1.0)/PX; sy=(2*by+1.0)/PX
    cents=[]
    for j in range(-200,201):
        for i in range(-200,201):
            cx=T0[0]+i*sx; cy=T0[1]+j*sy
            if cx<bx/PX+10 or cx>S['nx']-bx/PX-10 or cy-y0<by/PX+10 or cy-y0>A.shape[0]-by/PX-10: continue
            if np.hypot((cx-T0[0])*PX,(cy-T0[1])*PX)<3*semi.max(): continue
            if S['nuse'][int(round(cy-y0)),int(round(cx))]<1: continue
            cents.append((cx,cy))
    cents=np.array(cents).reshape(-1,2)
    peaks=[]; tgt=[]; ctrl={}
    for py,px in zip(S['ys'],S['xs']):
        dE=-(px-T0[0])*PX; dN=(py+y0-T0[1])*PX
        it=in_ell(dE,dN,semi*2+0.6,evec)
        ci=None
        if len(cents):
            d2=((cents[:,0]-px)/sx)**2+((cents[:,1]-(py+y0))/sy)**2; k=int(np.argmin(d2))
            if d2[k]<2: ci=k
        if not it and ci is None: continue
        f=S['feat'](py,px)
        if 'dE' not in f: continue
        if in_ell(f['dE'],f['dN'],semi,evec): f['where']='target'; tgt.append(f); peaks.append(f)
        elif ci is not None:
            cE=-(f['x']-cents[ci,0])*PX; cN=(f['y']-cents[ci,1])*PX
            if in_ell(cE,cN,semi,evec): f['where']='control'; f['ctrl']=ci; peaks.append(f); ctrl.setdefault(ci,[]).append(f)
            elif it: f['where']='near'; peaks.append(f)
        elif it: f['where']='near'; peaks.append(f)
    out['peaks']=peaks; out['n_control']=int(len(cents)); out['control_centres']=cents.tolist()
    out['n_control_any_sn5']=len(ctrl); out['n_control_pass_R1_5_7']=sum(any(f['ok'] for f in v) for v in ctrl.values())
    out['n_target_sn5']=len(tgt); out['n_target_pass_R1_5_7']=sum(f['ok'] for f in tgt)
    # at the predicted place and best in ellipse regardless of threshold
    iy,ix=int(round(T0[1]-y0)),int(round(T0[0]))
    out['at_pred']=dict(sn=float(SN[iy,ix]),A=float(A[iy,ix]),sigA=float(1/np.sqrt(S['den'][iy,ix])) if S['den'][iy,ix]>0 else None,nuse=int(S['nuse'][iy,ix]))
    r=int(np.ceil(semi.max()/PX))+2; yy,xx=np.mgrid[max(0,iy-r):iy+r+1,max(0,ix-r):ix+r+1]
    m=in_ell(-(xx-T0[0])*PX,(yy+y0-T0[1])*PX,semi,evec)
    sub=np.where(m,SN[yy,xx],-99); k=np.unravel_index(np.argmax(sub),sub.shape)
    out['max_in_ellipse']=dict(sn=float(sub[k]),dE=float(-(xx[k]-T0[0])*PX),dN=float((yy[k]+y0-T0[1])*PX),A=float(A[yy[k],xx[k]]))
    out['ellipse_frac_covered']=float((S['nuse'][yy,xx][m]>0).mean())
    out['ellipse_frac_all_warps']=float((S['nuse'][yy,xx][m]==out['nwarp']).mean())
    c=160; ya,yb=max(0,iy-c),iy+c+1; xa,xb=max(0,ix-c),ix+c+1
    np.savez_compressed(WORK+f'{obj}_{nt}_map.npz',SN=SN[ya:yb,xa:xb].astype('f4'),A=A[ya:yb,xa:xb].astype('f4'),nuse=S['nuse'][ya:yb,xa:xb].astype('i1'),org=[xa,ya+y0])
    # injections
    best=[f for f in tgt if f['ok']]; Ainj=max(best,key=lambda f:f['sn'])['A'] if best else 1.0
    rng=np.random.default_rng(int(nt)); gx,gy=np.meshgrid(np.arange(60,S["nx"]-60,72),np.arange(y0+50,out["y1"]-50,72))
    ix_=gx.ravel()+rng.uniform(-8,8,gx.size); iy_=gy.ravel()+rng.uniform(-8,8,gx.size)
    keep=[]
    for x,y in zip(ix_,iy_):
        a,b=int(round(y-y0)),int(round(x))
        blk=SN[max(0,a-r):a+r+1,max(0,b-r):b+r+1]; nu=S['nuse'][a,b]
        keep.append(bool(blk.max()<4 and nu>=1 and np.hypot(x-T0[0],y-T0[1])*PX>3*semi.max()))
    keep=np.array(keep); ix_,iy_=ix_[keep],iy_[keep]
    o2,S2=process(obj,nt,ents,inj=dict(x=ix_,y=iy_,A=Ainj),real=out)
    rec=[];dEs=[];dNs=[];sns=[]
    for x,y in zip(ix_,iy_):
        d=np.hypot(S2['xs']-x,S2['ys']+y0-y); k=np.nonzero(d<6)[0]
        okk=False
        for q in k:
            f=S2['feat'](S2['ys'][q],S2['xs'][q])
            if f.get('ok') and 'x' in f:
                okk=True; dEs.append(-(f['x']-x)*PX); dNs.append((f['y']-y)*PX); sns.append(f['sn']); break
        rec.append(okk)
    out['inject']=dict(A=float(Ainj),n=int(len(rec)),recovered=int(sum(rec)),frac=float(np.mean(rec)) if rec else None,
        sd_dE=float(np.std(dEs)) if len(dEs)>5 else None,sd_dN=float(np.std(dNs)) if len(dNs)>5 else None,
        mean_dE=float(np.mean(dEs)) if dEs else None,mean_dN=float(np.mean(dNs)) if dNs else None,med_sn=float(np.median(sns)) if sns else None)
    json.dump(out,open(WORK+f'{obj}_{nt}.json','w'))
    b=max(best,key=lambda f:f['sn']) if best else None
    print(obj,nt,out['filters'],'see %.2f'%out['seeing_arcsec'],'pred sn %.1f expSN %.1f'%(out['at_pred']['sn'],1/out['at_pred']['sigA'] if out['at_pred']['sigA'] else 0),
          'maxell %.1f'%out['max_in_ellipse']['sn'],'tgt>=5:',out['n_target_sn5'],'pass:',out['n_target_pass_R1_5_7'],
          ('best sn %.1f dE %.2f dN %.2f A %.2f'%(b['sn'],b['dE'],b['dN'],b['A'])) if b else '-',
          'ctrl %d/%d'%(out['n_control_pass_R1_5_7'],out['n_control']),'inj %s/%s'%(out['inject']['recovered'],out['inject']['n']),flush=True)
if __name__=='__main__':
    os.makedirs(WORK,exist_ok=True)
    N=nights(); keys=sorted(N); part,nparts=int(sys.argv[1]),int(sys.argv[2])
    sel=sys.argv[3:] 
    for k in keys[part::nparts]:
        if sel and f'{k[0]}_{k[1]}' not in sel: continue
        if os.path.exists(WORK+f'{k[0]}_{k[1]}.json') and not sel: continue
        try: night(k[0],k[1],N[k])
        except Exception as ex:
            import traceback; traceback.print_exc(); print('ERR',k,ex,flush=True)
            json.dump(dict(object=k[0],night=k[1],error=str(ex)[:200],filters=''.join(e['filter'] for e in N[k])),open(WORK+f'{k[0]}_{k[1]}.json','w'))
