import sys,json,pickle,numpy as np
S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'; sys.path.insert(0,S); import rf; from search import orbit; from astropy.time import Time
Q=json.load(open(S+'phot3.json')); R=json.load(open(S+'j3_ssois.json')); m={r['image'][:17]:(r['mjd'],r['exptime']) for r in R if r['archive']=='decam'}; rows=[]
for d,im in zip(('80','102'),('2496200-2496203 (stack of 4)','2500352-2500361 (stack of 10)')): v=rf.N[d]; L=v['L'][0]; rows.append(dict(image=im,telescope='CFHT MegaCam',obscode='568',filter='u',mjd_mid_utc=v['mjd'],ra_deg=L['ra'],dec_deg=L['dec'],sigma_arcsec=.25,mag=round(L['u'],2),mag_err=None))
for q in Q: rows.append(dict(image=q['image'],telescope='CTIO 4 m DECam',obscode='W84',filter=q['band'],mjd_mid_utc=m[q['image']][0],exptime_s=m[q['image']][1],ra_deg=q['ra'],dec_deg=q['dec'],sigma_arcsec=round(max(q['sig'],.06),3),mag=round(q['mag'],2),mag_err=round(q['err'],2)))
c=np.cos(np.radians(20.77095)); ra=203.93345-.05/3600/c; de=20.77095+.08/3600; t=Time('2024-04-01T04:17:06',scale='utc').mjd
rows.append(dict(image='c4d_240401_041621',telescope='CTIO 4 m DECam',obscode='W84',filter='i',mjd_mid_utc=t,exptime_s=90.,ra_deg=float(sys.argv[1]) if len(sys.argv)>1 else ra,dec_deg=float(sys.argv[2]) if len(sys.argv)>2 else de,sigma_arcsec=.07,mag=21.50,mag_err=.06,note='measured by the reviewer, see peak3_review.md'))
rows.sort(key=lambda r:r['mjd_mid_utc'])
for r in rows: r['utc_mid']=Time(r['mjd_mid_utc'],format='mjd').isot[:21]
D=[(r['mjd_mid_utc'],r['ra_deg'],r['dec_deg'],r['sigma_arcsec'],'cfht' if 'CFHT' in r['telescope'] else 'decam') for r in rows]
x,C,a,b,c2=rf.fit(D,wprior=1e-3,it=50); p=rf.draw(x,C); b0=(rf.mu+rf.Lc@x)[None]; q=orbit.pack(rf.fr,b0,np.zeros(1)); qs=orbit.pack(rf.fr,p,np.zeros(len(p)))
for r,e,n in zip(rows,a,b): r['residual_E_N_arcsec']=[round(float(e),3),round(float(n),3)]
s=rf.sky(np.r_[b0,p],[rf.obs(61398.0,'decam')])[0]
out=dict(status='private; nothing submitted',version=2,made='2026-12-24',changes='v1 times of the DECam images were exposure ends; here the middle. 2024 image added. Refit.',frame='ICRF, tied to Legacy Surveys stars (Gaia)',observations=rows,orbit=dict(elements={k:float(v[0]) for k,v in q['el'].items()},formal_sigma={k:float(v.std()) for k,v in qs['el'].items()},units='au, deg; heliocentric, ecliptic J2000',epoch_jd_tdb=float(q['jd'][0]),barycentric_icrf_state_au_auday=q['bary'][0].tolist(),chi2=round(c2,2),numbers=2*len(D),parameters=6,forces='Sun and 8 planets, DE440'))
json.dump(out,open('/home/user/tess-moving-objects/results/followup/peak3_astrometry_v2.json','w'),indent=1); print('chi2',c2,'of',2*len(D),out['orbit']['elements'],out['orbit']['formal_sigma']); print([(r['image'][:17],r['utc_mid'],r['residual_E_N_arcsec']) for r in rows]); print('2026-12-25.0 from Chile',s[:,0],s[:,1:].std(1)*3600)
