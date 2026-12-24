"""Write mpc/A24.json, mpc/A24_W84.psv and mpc/A24.png."""
from orbit import *; from datetime import datetime,timezone
RT='/home/user/tess-moving-objects/mpc/'; J=lambda n:json.load(open(W+n))
D=J('places_res.json'); O=J('orbit.json'); C=J('cmp.json'); M=J('phot.json'); T=J('tess.json'); P=[];r3=lambda v:round(float(v),3)
for o in D['positions']:
    t=Time(o['mid'],format='mjd',scale='utc',precision=3).isot+'Z'; m=M.get(o['image']); c=C[o['image']]
    P.append(dict(image=o['image'],stn='W84',utc_mid=t,ra_deg=round(o['ra'],7),dec_deg=round(o['dec'],7),rms_ra=r3(o['rms'][0]),rms_dec=r3(o['rms'][1]),sn=round(o['sn'],1),mag=m and round(m['mag'],2),mag_err=m and round(m['mag_err'],2),band=m and 'P'+o['filt'],filter=o['filt'],exptime_s=o['exptime'],program=o['program'],expnum=o['expnum'],ccd=o['id'].split('-')[-1],n_gaia=o['n_gaia'],star_scatter=[r3(v) for v in o['star_rms']],centroid_err=[r3(v) for v in o['cen']],tie_err=[r3(v) for v in o['tie']],floor=o['floor'],width=round(o['width'],2),chi2=round(o['chi2'],2),empty_nights=o['n_empty_nights'],code2_dra=r3(c['d'][0]),code2_ddec=r3(c['d'][1]),code2_sn=c['sn2'],res_ra=r3(o['res'][0]),res_dec=r3(o['res'][1])))
X=[]
for o in D['failed']:
    e=dict(image=o['image'],reason=o['reason'],filter=o['filt'])
    if o.get('ra'): e.update(sn=round(o['sn'],1),ra_deg=round(o['ra'],7),dec_deg=round(o['dec'],7),minus_orbit=[r3(v) for v in o['minus_orbit']])
    X.append(e)
X+=[dict(image='TESS sectors 1, 28 and 69',reason='sums of many images; the peaks are compared with the orbit, not reported'),dict(image='other exposures in the list of the earlier review (S/N under 5 there, or place off the chip)',reason='no claim; not measured again')]
el={k:round(v,7) for k,v in O['el'].items()}
json.dump(dict(object='A24',trkSub='TMOA24',written_utc=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),status='draft; nothing was sent to anyone; no astronomer has checked this',orbit=dict(epoch_jd_tdb=T0,scale='TDB',frame='heliocentric, ecliptic J2000',elements=el,errors={k:float('%.2g'%v) for k,v in O['err'].items()},rms_arcsec=round(O['rms'],3),chi2=round(O['chi2'],1),dof=2*O['n']-6,arc=[P[0]['utc_mid'],P[-1]['utc_mid']],state_bary_icrf=O['state'],cov=O['cov'],left_out=O['leave'],test=J('orbit_test.json'),tess=T),positions=P,excluded=X,asteroids=J('ast.json')),open(RT+'A24.json','w'),indent=1)
n=len({int(o['mid']-.7) for o in D['positions']}); one=sum(1 for k in O['leave'] if k['n']==1)
H=['# version=2022','# observatory','! mpcCode W84','! name Cerro Tololo-DECam','# submitter','! name [submitter]','# measurers','! name [submitter]','# telescope','! name Blanco 4m','! design Reflector','! aperture 4.0','! detector CCD','! pixelScale 0.263','# comment',f'! line Archival DECam images, NOIRLab Astro Data Archive, {n} nights, 2014 to 2023.','! line One orbit fits all positions. Times are mid-exposure.','! line First seen in TESS images (Sectors 1, 28 and 69).'.replace('First seen','Seen before'),f'! line {one} nights have a single position: these are archival images and cannot be repeated.','! line Search, measurements and checks were done with AI tools. No astronomer has checked them.','! line All code, measurements and checks: https://github.com/darshp848/tess-moving-objects','permID|trkSub|obsSubID|mode|stn|obsTime|ra|dec|rmsRA|rmsDec|astCat|mag|rmsMag|band|photCat|exp|remarks']
for p in P: H.append('|'.join(['','TMOA24',p['image'],'CCD','W84',p['utc_mid'],'%.7f'%p['ra_deg'],'%+.7f'%p['dec_deg'],'%.3f'%p['rms_ra'],'%.3f'%p['rms_dec'],'Gaia3']+(['%.2f'%p['mag'],'%.2f'%p['mag_err'],p['band'],'PS1_DR2'] if p['mag'] else ['','','',''])+['%g'%p['exptime_s'],f"{p['program']} expnum {p['expnum']}"]))
open(RT+'A24_W84.psv','w').write('\n'.join(H)+'\n'); print(n,'nights',one,'single')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f,A=plt.subplots(6,10,figsize=(12,8.4)); A=A.reshape(3,2,10); [a.axis('off') for a in A.flat]
for i,o in enumerate(D['positions']):
    a=np.load(W+f"stamp/{o['image']}.npz"); u=[q for q in o['others'] if 'sn' in q][0]; b=np.load(W+f"stamp/{o['image']}__{u['name']}.npz"); k,j=divmod(i,10)
    for r,(z,t) in enumerate(((a,o['image'][4:]+' '+o['filt']),(b,'other: '+u['name'][4:10]+' '+u['filt']))): A[k,r,j].imshow(z['a'],vmin=-2*z['s'],vmax=6*z['s'],cmap='gray_r',origin='lower'); A[k,r,j].set_title(t,fontsize=6.5,pad=2); h=[z['a'].shape[1]/2-.5,z['a'].shape[0]/2-.5]; A[k,r,j].plot([h[0]-9,h[0]-5],[h[1]]*2,'r-',lw=1); A[k,r,j].plot([h[0]]*2,[h[1]+5,h[1]+9],'r-',lw=1)
f.suptitle('A24: upper rows, the 29 reported images; below each, the same sky place on another night. Each box 11 x 11 arcsec, chip axes.',fontsize=9); f.tight_layout(); f.savefig(RT+'A24.png',dpi=95)
