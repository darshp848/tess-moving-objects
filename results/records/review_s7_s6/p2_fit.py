import numpy as np, json, sys
sys.path.insert(0,'/home/user/review7'); import orb
# positions listed by session F (DECam, topocentric CTIO)
T='''57089.12105 109.033537 8.632927 0.35
57450.11762 110.057626 7.908874 0.35
58800.36030 115.735196 4.993075 0.2
58828.35814 115.406978 4.874185 0.2
58828.36115 115.406914 4.874194 0.2
58879.16757 114.465226 4.901322 0.25
58882.24833 114.408889 4.911908 0.2
58882.24901 114.408885 4.911926 0.2
58925.13812 113.839974 5.112343 0.2
58925.13930 113.839956 5.112370 0.2
59972.26629 117.460605 2.695223 0.2'''
A=np.array([l.split() for l in T.splitlines()],float); mjd,ra,de,sig=A.T
jd,ob=orb.obs_pos(mjd,'W84')
G=json.load(open('/home/user/review7/p2_F.json'))['orbit_G']; t0=G['epoch_jd_tdb']; s0=np.array(G['barycentric_icrf_state'])
print('their orbit G against all 11 places (arcsec E,N):'); r=orb.resid(s0,t0,jd,ob,ra,de,1.0); n=len(jd)
for i in range(n): print('  %.5f %+6.2f %+6.2f'%(mjd[i],r[i],r[n+i]))
s,cov,chi,f=orb.fit(s0,t0,jd,ob,ra,de,sig)
print('my fit all 11: chi2 %.2f dof %d'%(chi,2*n-6)); 
for i in range(n): print('  %.5f %+6.2f %+6.2f'%(mjd[i],f[i]*sig[i],f[n+i]*sig[i]))
el=orb.elements(s,t0); print('helio elements',{k:round(v,4) for k,v in el.items()}); print('bary elements',{k:round(v,4) for k,v in orb.elements(s,t0,False).items()})
# formal errors on a,e,i by sampling
rng=np.random.default_rng(1); S=rng.multivariate_normal(s,cov,300); E=np.array([[orb.elements(x,t0)[k] for k in 'aeiq'] for x in S]); print('formal errors a e i q',E.std(0).round(4))
np.save('/home/user/review7/p2_state.npy',np.r_[t0,s]); np.save('/home/user/review7/p2_cov.npy',cov)
# leave one night out
nights=np.floor(mjd-0.5).astype(int)
print('leave one night out: night, predicted minus observed (E,N arcsec), 1-sigma of prediction (major axis)')
for nt in np.unique(nights):
    m=nights!=nt; s2,c2,ch2,_=orb.fit(s0,t0,jd[m],ob[m],ra[m],de[m],sig[m])
    rr=orb.resid(s2,t0,jd,ob,ra,de,1.0); k=np.where(~m)[0]
    # prediction error
    S=rng.multivariate_normal(s2,c2,60); pr=[]
    for x in S:
        q=orb.resid(x,t0,jd[k[:1]],ob[k[:1]],ra[k[:1]],de[k[:1]],1.0); pr.append(q)
    pr=np.array(pr); ev=np.sqrt(np.linalg.eigvalsh(np.cov(pr.T)))
    print('  MJD %d  chi2 of rest %.2f  '%(nt,ch2),' ; '.join('%+.2f %+.2f'%(rr[i],rr[n+i]) for i in k),'  pred sigma %.2f x %.2f'%(ev[1],ev[0]))
