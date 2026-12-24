import numpy as np, json, sys
sys.path.insert(0,'/home/user/review7'); import orb, tess
def tess_obs(sec,cam,ccd,pts,sig=5.0):
    """pts: list of (btjd, x, y) -> rows (jd, 'TESS', ra, dec, sig)"""
    w,H=tess.wcs(sec,cam,ccd); o=[]
    for t,x,y in pts:
        a,d=w.all_pix2world(x,y,0); o.append((t+2457000.0,'TESS',float(a),float(d),sig,'S%d'%sec))
    return o
def build(rows):
    """rows: (time, site, ra, dec, sig, label); time is MJD UTC for ground, JD TDB for TESS"""
    jd=[];ob=[]
    for t,site,ra,de,sg,lb in rows:
        if site=='TESS': jd.append(t); ob.append(orb.tess_pos([t])[0])
        else:
            j,o=orb.obs_pos([t],site); jd.append(j[0]); ob.append(o[0])
    A=np.array([[r[2],r[3],r[4]] for r in rows]); return np.array(jd),np.array(ob),A[:,0],A[:,1],A[:,2],np.array([r[5] for r in rows])
def run(name,rows,s0,t0,loo=True,quiet=False):
    jd,ob,ra,de,sg,lb=build(rows); n=len(jd)
    s,cov,chi,f=orb.fit(s0,t0,jd,ob,ra,de,sg)
    s,cov,chi,f=orb.fit(s,t0,jd,ob,ra,de,sg)
    print(name,': chi2 %.2f for %d numbers, 6 parameters'%(chi,2*n))
    for i in range(n): print('   %-8s %.5f  %+7.2f %+7.2f arcsec (sigma %.2f)'%(lb[i],jd[i]-2400000.5,f[i]*sg[i],f[n+i]*sg[i],sg[i]))
    print('   helio',{k:round(float(v),4) for k,v in orb.elements(s,t0).items()})
    print('   bary ',{k:round(float(v),4) for k,v in orb.elements(s,t0,False).items()})
    rng=np.random.default_rng(1)
    try:
        S=rng.multivariate_normal(s,cov,300); E=np.array([[orb.elements(x,t0)[k] for k in 'aeiq'] for x in S]); print('   formal errors a e i q',E.std(0).round(5))
    except Exception as e: print('   no errors',e)
    np.save(name+'_state.npy',np.r_[t0,s]); np.save(name+'_cov.npy',cov)
    if loo:
        print('   leave one night out: predicted minus observed (E, N arcsec); 1-sigma region of the prediction')
        for nt in dict.fromkeys(lb):
            m=lb!=nt
            if m.sum()<3: continue
            s2,c2,ch2,_=orb.fit(s,t0,jd[m],ob[m],ra[m],de[m],sg[m]); rr=orb.resid(s2,t0,jd,ob,ra,de,1.0); k=np.where(~m)[0]
            try:
                S=rng.multivariate_normal(s2,c2,50); pr=np.array([orb.resid(x,t0,jd[k[:1]],ob[k[:1]],ra[k[:1]],de[k[:1]],1.0) for x in S]); ev=np.sqrt(np.abs(np.linalg.eigvalsh(np.cov(pr.T))))
            except Exception: ev=[np.nan,np.nan]
            print('     %-10s chi2 of rest %.2f : '%(nt,ch2),' ; '.join('%+.2f %+.2f'%(rr[i],rr[n+i]) for i in k),'  region %.2f x %.2f'%(ev[1],ev[0]),flush=True)
    return s,cov
