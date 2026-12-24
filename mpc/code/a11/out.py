"""Writes mpc/A11.json, mpc/A11_W84.psv and mpc/A11.png."""
from ofit import *; from astropy.time import Time; import subprocess
M='/home/user/tess-moving-objects/mpc/'; K=json.load(open(S+'a11/code1_locked.json')); D=K['positions']; F=json.load(open(S+'a11/ofit.json')); PH={r[1]:r for r in json.load(open(S+'a11/r3phot.json')) if r[0]=='t'}; R3=[r for r in json.load(open(S+'a11/r3phot.json')) if r[0]=='r']; B={p['image']:p for p in json.load(open(M+'code2/A11.json'))['positions']}; T=json.load(open(S+'a11/tests.json')); TE=json.load(open(S+'a11/tess.json')); A=[a for a in json.load(open(S+'a11/ast2.json')) if 'dE' in a]
ns,m,ra,de,sE,sN=data(); x=np.array(F['x']); Cv=np.array(F['C']); E=els(x,Cv); jd,P=orb.site(m); q=orb.places(x,jd,P,T0)[0]; Sb=np.array([orb.K[0,10].compute(j)/orb.AU for j in jd]); mags=[]; pos=[]
for i,n in enumerate(ns):
    k=D[n]; b=B[n]; ph=PH[n]; r2=a2=q[i]; 
    r3=[dict(night=r[2][4:10],image=r[2],band=r[3],sn_max=round(r[4],1),limit_5sigma=round(r[6],1)) for r in R3 if r[1]==n and r[4]==r[4]]
    pos.append(dict(image=n,chip=k['id'],stn='W84',utc_mid=Time(m[i],format='mjd',scale='utc').isot+'Z',ra_deg=round(ra[i],7),dec_deg=round(de[i],7),rms_ra=round(sE[i],3),rms_dec=round(sN[i],3),sn=round(k['sn'],1),mag=round(ph[3],2),mag_err=round(ph[4],2),band=k['filter'],exptime_s=k['exptime'],program=k['program'],expnum=k['expnum'],n_gaia=k['n_gaia'],gaia_rms=[round(v,3) for v in k['rms']],width_over_stars=round(k['width']/k['star_width'][0],2),chi2_shape=round(k['chi2'],2),fwhm_arcsec=round(k['fwhm'],2),edge_px=round(k['edge']),err_parts=dict(centroid=[round(v,3) for v in k['cen']],tie=[round(v,3) for v in k['tie']],floor=.02),code2_dra=round((b['ra_deg']-ra[i])*np.cos(np.radians(de[i]))*3600,3),code2_ddec=round((b['dec_deg']-de[i])*3600,3),res_ra=round(F['resE'][i],3),res_dec=round(F['resN'][i],3),other_nights=r3,added=n in('c4d_181103_040710','c4d_181103_041058')))
rms=float(np.sqrt(np.mean(np.r_[F['resE'],F['resN']]**2)))
# H from r: distance terms, slope 0.15
h=[]
for i,n in enumerate(ns):
    if D[n]['filter']!='r' : continue
    lt=q[i,2]/orb.C; st=orb.solve_ivp(orb.rhs,(T0,jd[i]-lt),x,rtol=1e-11,atol=1e-13).y[:3,-1]; rs=np.linalg.norm(st-Sb[i]); dl=q[i,2]; R=np.linalg.norm(P[i]-Sb[i]); al=np.arccos((rs**2+dl**2-R**2)/(2*rs*dl)); f=[np.exp(-a*np.tan(al/2)**b) for a,b in((3.33,.63),(1.87,1.22))]; h.append(PH[n][3]-5*np.log10(rs*dl)+2.5*np.log10(.85*f[0]+.15*f[1])); print(n,'r %.2f delta %.2f phase %.2f'%(rs,dl,np.degrees(al)),h[-1])
H=float(np.mean(h)); print('H_r %.2f rms %.3f'%(H,rms),{k:(round(float(a),4),round(b,4)) for k,(a,b) in E.items()})
J=dict(object='A11',trkSub='TMOA11',status='draft; nothing was sent to anyone; no astronomer has checked this',code1_locked_utc=K['locked_utc'],orbit=dict(source='the seven ground positions alone',epoch_jd_tdb=T0,scale='TDB',frame='heliocentric, J2000 ecliptic',elements={k:round(float(a),6) for k,(a,b) in E.items()},errors={k:float('%.2g'%b) for k,(a,b) in E.items()},barycentric_icrf_state=F['x'],covariance=F['C'],chi2=round(F['chi2'],2),dof=2*len(ns)-6,rms_arcsec=round(rms,3),arc_days=round(m.max()-m.min(),1),H_r=round(H,2),H_note='from two r magnitudes, slope 0.15; V about 0.5 fainter'),orbit_tests=T,tess=dict(track_minus_ground_orbit_E=[round(v,1) for v in TE['dE']],N=[round(v,1) for v in TE['dN']],fit_with_tess=dict(chi2=round(TE['chi2'],2),elements=TE['el'])),asteroids=A,positions=pos,excluded=[dict(image='c4d_181101_053858',reason='the predicted place is 13 pixels outside chip S24; no other chip holds it'),dict(image='c4d_181017_052548 and c4d_181105_034940',reason='named by an earlier session: the place falls on no chip'),dict(image='ZTF images, July 2019 to March 2022 (group)',reason='rest on sums of images; no single image reaches S/N 5'),dict(image='Mt Lemmon G96 and I52, 2019 to 2026 (group)',reason='rest on sums of images of a night'),dict(image='Bok 2.3 m, 2025-01-23 (group)',reason='sum of four images, thin cloud; one single image is 5.1 but no other night shows whether fixed light is there'),dict(image='TESS Sectors 18, 58 and 85 (group)',reason='sums of a whole sector; compared with the orbit, not reported')])
json.dump(J,open(M+'A11.json','w'),indent=1,default=float)
L='''# version=2022
# observatory
! mpcCode W84
! name Cerro Tololo-DECam
# submitter
! name [submitter]
# measurers
! name [submitter]
# telescope
! name Blanco 4m
! design Reflector
! aperture 4.0
! detector CCD
! pixelScale 0.263
# comment
! line DRAFT, not submitted. No astronomer has checked this.
! line Archival DECam images, NOIRLab Astro Data Archive, 4 nights, 2014 and 2018.
! line One orbit fits all positions. Times are mid-exposure.
! line The 2014 night has a single position. The 2018 positions alone cannot test it.
! line It agrees with an orbit from other telescopes (sums of images, not reported here).
! line Seen before in TESS images (Sectors 18, 58 and 85).
! line These are archival images and cannot be repeated.
! line Search, measurements and checks were done with AI tools.
! line All code, measurements and checks: https://github.com/darshp848/tess-moving-objects
permID|trkSub|obsSubID|mode|stn|obsTime|ra|dec|rmsRA|rmsDec|astCat|mag|rmsMag|band|photCat|exp|remarks'''.split('\n')
for p in sorted(pos,key=lambda p:p['utc_mid']): L.append('|TMOA11|%s|CCD|W84|%s|%.7f|%+.7f|%.3f|%.3f|Gaia3|%.2f|%.2f|P%s|PS1_DR2|%d|%s expnum %d'%(p['image'],p['utc_mid'],p['ra_deg'],p['dec_deg'],p['rms_ra'],p['rms_dec'],p['mag'],p['mag_err'],p['band'],round(p['exptime_s']),p['program'],p['expnum']))
open(M+'A11_W84.psv','w').write('\n'.join(L)+'\n')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f,a=plt.subplots(1,len(ns),figsize=(2.3*len(ns),2.7))
for z,n in zip(a,ns):
    k=D[n]; G=Frame(k['id']); u=np.linspace(-6,6,81); X,Y=np.meshgrid(u,u); w=G.w.all_world2pix(k['ra']+X/3600/np.cos(np.radians(k['dec'])),k['dec']+Y/3600,0); c=map_coordinates(gaussian_filter(G.a,.8),[w[1],w[0]],order=1,mode='constant'); z.imshow(c,origin='lower',extent=(-6,6,-6,6),cmap='gray_r',vmin=-2*G.n*.4,vmax=k['flux']/(1.13*G.f**2)*1.1); z.invert_xaxis(); z.plot([-4,-2],[0,0],'C1',lw=1); z.plot([0,0],[2,4],'C1',lw=1); z.set_title('%s %s\nS/N %.0f'%(n[4:],k['filter'],k['sn']),fontsize=8); z.tick_params(labelsize=6)
a[0].set_ylabel('north (arcsec)',fontsize=7); a[0].set_xlabel('east (arcsec), east is left',fontsize=7); plt.tight_layout(); plt.savefig(M+'A11.png',dpi=90)
