from fit import *; from fit import t0
idx=np.arange(len(rows))
s,c,cov,ok,rho=best_fit(idx)
dra,dde=resid(s,idx,ra,dec)
_,tr=predict(s)
tm=tdb.mean(); el=elements(tr,tm)
# element errors by sampling the covariance
rng=np.random.default_rng(1); L=np.linalg.cholesky(cov); sam=[]; rs=[]
for _ in range(300):
    s2=s+L@rng.standard_normal(6); _,t2=predict(s2,[]) ; e2=elements(t2,tm); sam.append([e2[k] for k in 'aeiq'])
    rs.append([helio_r(t2,t) for t in tdb])
sam=np.array(sam); rs=np.array(rs)
dof=2*len(rows)-6
out=dict(converged=bool(ok),start_rho=rho,n_pos=len(rows),chi2=float(c),dof=dof,chance=float(chi2dist.sf(c,dof)),
 rms_ra=float(np.sqrt(np.mean(dra**2))),rms_dec=float(np.sqrt(np.mean(dde**2))),
 max_resid_sigma=float(max(np.abs(dra/sra).max(),np.abs(dde/sdec).max())),
 elements=el,sig=dict(zip('aeiq',sam.std(0).tolist())),
 r_sun_at_positions=[float(helio_r(tr,t)) for t in tdb],r_sun_sigma=rs.std(0).tolist(),r_min_sampled=float(rs.min()),e_max_sampled=float(sam[:,1].max()),
 resid=[dict(t=rows[i]['t'],dra=float(dra[i]),ddec=float(dde[i]),sra_n=float(dra[i]/sra[i]),sdec_n=float(dde[i]/sdec[i])) for i in idx],
 state_bary_eq_au_aud=s.tolist(),t0_jd_tdb=t0)
json.dump(out,open('fit_all.json','w'),indent=1); np.save('s_all.npy',s)
print(json.dumps({k:v for k,v in out.items() if k not in('resid','state_bary_eq_au_aud')},indent=1))
for r_ in out['resid']: print(r_['t'],'%+.3f %+.3f  %+.2f %+.2f'%(r_['dra'],r_['ddec'],r_['sra_n'],r_['sdec_n']))
