import json,numpy as np; from measA import LIST,D,V2,untan; import orbit as O; from datetime import datetime,timezone
from scipy.stats import chi2 as CH
A,B,I,T=(json.load(open(D+f'dat/{n}.json')) for n in('A','B','inj','times')); rows=[]
for k,c in LIST:
    a,b,i,t=A[k],B[k],I[k],T[k]; cd=np.cos(np.radians(a['dec'])); ra=(a['ra']+b['ra'])/2; de=(a['dec']+b['dec'])/2; AB=((a['ra']-b['ra'])*cd*3600,(a['dec']-b['dec'])*3600)
    alt=((a['alt']['ra']-a['ra'])*cd*3600,(a['alt']['dec']-a['dec'])*3600); col=(abs(a['color_E'])*.2,abs(a['color_N'])*.2); s=[]; tie=[]
    for n,ax in enumerate('EN'): q=np.sqrt(max(a['tie_'+ax],b['tie_'+ax])**2+(alt[n]/2)**2+col[n]**2+.01**2); tie.append(q); s.append(np.hypot(i['inj_mean'][n],q))
    m=b_=i['magB']; em=np.sqrt(i['emagB']**2+.02**2)
    rows.append(dict(image='c4d_'+k,expnum=t['expnum'],ccd=t['ccd'],ccdnum=t['ccdnum'],x_px=round(b['x']+1,2),y_px=round(b['y']+1,2),obscode='W84',filter=V2[k]['filter'],utc_mid=t['utc'],mjd_mid_utc=round(t['mjd'],8),exptime_s=t['exptime'],ra_deg=round(ra,7),dec_deg=round(de,7),sigma_ra_cosdec_arcsec=round(s[0],3),sigma_dec_arcsec=round(s[1],3),centroid_error_arcsec=[round(float(q),3) for q in i['inj_mean']],star_tie_error_arcsec=[round(float(q),3) for q in tie],
      mag=round(m,2),mag_err=round(float(em),2),mag_aperture_codeA=round(i['magA'],2),mag_aperture_err=round(float(np.hypot(i['emagA'],.02)),2),mag_system='AB, DECam natural system, Legacy Surveys DR10 PSF stars',mag_n_stars=i['n_cal'],mag_star_scatter=round(i['zp_scatter'][0],3),snr=round(i['snr'],1),fwhm_arcsec=round(i['fwhm_arcsec'],2),
      n_gaia_codeA=a['n_gaia'],rms_gaia_codeA_arcsec=[round(a['rms_E'],3),round(a['rms_N'],3)],n_gaia_codeB=b['n_gaia'],mad_gaia_codeB_arcsec=[round(b['mad_E'],3),round(b['mad_N'],3)],rms_gaia_codeB_arcsec=[round(b['rms_E'],3),round(b['rms_N'],3)],codeA=dict(ra=round(a['ra'],7),dec=round(a['dec'],7)),codeB=dict(ra=round(b['ra'],7),dec=round(b['dec'],7)),A_minus_B_arcsec=[round(q,3) for q in AB],final_minus_v2_arcsec=[round((ra-V2[k]['ra_deg'])*cd*3600,3),round((de-V2[k]['dec_deg'])*3600,3)],airmass=t['airmass'],proposal=t['propid'],observers=t['observer']))
g=lambda k:np.array([r[k] for r in rows],float); mj,ra,de,sE,sN=(g(k) for k in('mjd_mid_utc','ra_deg','dec_deg','sigma_ra_cosdec_arcsec','sigma_dec_arcsec')); x0=np.load('/home/user/review2/state_b.npy')
x,C,r,c2=O.fit(x0,mj,ra,de,sE,sN); n=len(mj); e,s=O.el(x),O.elerr(x,C); print('chi2 %.2f of %d-6, P(<=)=%.3f P(>=)=%.3f'%(c2,2*n,CH.cdf(c2,2*n-6),CH.sf(c2,2*n-6)))
for k in e: print(k,'%.6f +- %.6f'%(e[k],s[k]))
eb,sb=O.el(x,bary=True),O.elerr(x,C,bary=True); print('bary',{k:round(float(v),5) for k,v in eb.items()})
for j,w in enumerate(rows):
    w['residual_E_N_arcsec']=[round(float(r[j]*sE[j]),3),round(float(r[n+j]*sN[j]),3)]; w['residual_sigma']=[round(float(r[j]),2),round(float(r[n+j]),2)]
    print(w['image'],w['filter'],w['utc_mid'][:21],'%.7f %.7f'%(w['ra_deg'],w['dec_deg']),'sig %.3f %.3f'%(sE[j],sN[j]),'tie',w['star_tie_error_arcsec'],'mag %.2f %.2f (A %.2f)'%(w['mag'],w['mag_err'],w['mag_aperture_codeA']),'S/N',w['snr'],'A-B',w['A_minus_B_arcsec'],'res',w['residual_E_N_arcsec'],w['residual_sigma'],'v2',w['final_minus_v2_arcsec'])
for lab,src in (('A',A),('B',B)):
    q=O.fit(x,mj,np.array([src[k]['ra'] for k,_ in LIST]),np.array([src[k]['dec'] for k,_ in LIST]),sE,sN); print('code',lab,'alone: chi2 %.2f'%q[3],{k:round(float(v),5) for k,v in O.el(q[0]).items()})
night=np.floor(mj).astype(int); loo=[]
for nt in np.unique(night):
    m=night!=nt; q=O.fit(x,mj[m],ra[m],de[m],sE[m],sN[m]); jd,OB=O.setup(mj[~m]); p=O.pred(q[0],jd,OB); Z=np.array([O.pred(z,jd[:1],OB[:1])[0] for z in np.random.default_rng(2).multivariate_normal(q[0],q[1],60)]); cd=np.cos(np.radians(p[0,1])); sd=(Z[:,0].std()*cd*3600,Z[:,1].std()*3600)
    for j,h in enumerate(np.where(~m)[0]): loo.append(dict(image=rows[h]['image'],measured_minus_predicted_arcsec=[round(float((ra[h]-p[j,0])*cd*3600),3),round(float((de[h]-p[j,1])*3600),3)],prediction_error_arcsec=[round(float(v),3) for v in sd])); print('left out',loo[-1])
P=[('c4d_250601_032153 r 90 s','2025-06-01T03:22:38'),('c4d_250601_032758 r 90 s','2025-06-01T03:28:43'),('c4d_250716_002326 r 90 s','2025-07-16T00:24:11'),('now','2026-12-24T12:00:00'),('opposition season','2027-04-10T04:00:00')]; from astropy.time import Time
jd,OB=O.setup(Time([p[1] for p in P]).mjd); p=O.pred(x,jd,OB); Z=np.array([O.pred(z,jd,OB) for z in np.random.default_rng(3).multivariate_normal(x,C,80)]); pr=[]
for j,(l,u) in enumerate(P): cd=np.cos(np.radians(p[j,1])); pr.append(dict(what=l,utc_mid=u,ra_deg=round(float(p[j,0]),5),dec_deg=round(float(p[j,1]),5),sigma_E_N_arcsec=[round(float(Z[:,j,0].std()*cd*3600),2),round(float(Z[:,j,1].std()*3600),2)])); print(pr[-1])
json.dump(dict(rows=rows,x=x.tolist(),C=C.tolist(),el=e,es=s,eb=eb,esb=sb,chi2=c2,loo=loo,pred=pr),open(D+'dat/final.json','w'),indent=1,default=float)
