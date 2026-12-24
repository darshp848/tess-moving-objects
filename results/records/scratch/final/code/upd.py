import json,re; from datetime import datetime,timezone; D='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/final/'; R='/home/user/tess-moving-objects/results/followup/'
J=json.load(open(R+'peak3_final.json')); P=json.load(open(D+'dat/psmag.json')); F=json.load(open(D+'dat/fit12.json')); O=json.load(open(D+'dat/oth25.json')); A,B=(json.load(open(D+f'dat/{n}.json'))['250601_032153'] for n in 'AB'); I=json.load(open(D+'dat/inj.json'))['250601_032153']; md=open(R+'peak3_final.md').read()
r5=lambda q:{k:round(v,7) if abs(v)<1e5 else round(v,2) for k,v in q.items()}; g3=lambda q:{k:float('%.3g'%v) for k,v in q.items()}
def ps(o,p):
    o.update(mag=p['mag'],mag_err=p['mag_err'],band_code=p['band_code'],mag_system='Pan-STARRS1 (AB), DR2 mean PSF magnitudes, stars with PS1 g-r 0.70 to 1.20 on the same chip',mag_n_stars=p['ps1_stars'],mag_star_scatter=p['ps1_star_scatter'],mag_check_colour_fit=p['check_mag_colour_fit'])
for o in J['observations']:
    if 'mag_decam' not in o:
        for a,b in (('mag','mag_decam'),('mag_err','mag_decam_err'),('mag_system','mag_decam_system'),('mag_n_stars','mag_decam_n_stars'),('mag_star_scatter','mag_decam_star_scatter'),('mag_aperture_codeA','mag_decam_aperture_codeA'),('mag_aperture_err','mag_decam_aperture_err')): o[b]=o.pop(a)
    k=o['image'][4:]; ps(o,P[k]); md=re.sub(r'(\| %s \| )(\w) \| [\d.]+ \+- [\d.]+ \|'%k,lambda m:'%s%s | %.2f +- %.2f | %.2f |'%(m.group(1),o['band_code'],o['mag'],o['mag_err'],o['mag_decam']),md)
J['mag']='code B PSF flux tied to Pan-STARRS1 DR2; mag_decam keeps the DECam-system value'; J['magnitudes_updated_utc']=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%MZ')
q=dict(verdict='no decision (S/N below 5 by every measure; image too shallow to fail)',used_in_final_orbit=False,image='c4d_250601_032153',expnum=1392531,ccd='S19',ccdnum=18,obscode='W84',filter='r',utc_mid='2025-06-01T03:22:38.091',mjd_mid_utc=round(F['mjd'],8),exptime_s=90,ra_deg=round(F['ra'],7),dec_deg=round(F['dec'],7),sigma_ra_cosdec_arcsec=round(F['s'][0],3),sigma_dec_arcsec=round(F['s'][1],3),snr_psf_fit=round(B['snr'],2),snr_best_within_0p5arcsec=4.62,snr_at_rule_place=4.2,snr_from_copies=round(I['snr'],2),mag_decam=round(I['magB'],2),mag_decam_err=round(I['emagB'],2),limit_5sigma_r_decam=[22.14,22.25],fwhm_arcsec=round(I['fwhm_arcsec'],2),zero_point_loss_mag=1.3,n_gaia_codeA=A['n_gaia'],n_gaia_codeB=B['n_gaia'],A_minus_B_arcsec=[round(v,3) for v in F['AB']],predicted_from_11_images=dict(ra_deg=round(F['pred'][0],7),dec_deg=round(F['pred'][1],7),sigma_E_N_arcsec=[round(v,3) for v in F['ps']]),measured_minus_predicted_E_N_arcsec=[round(v,3) for v in F['d']],in_sigma=[round(v,2) for v in F['ds']],chance_of_offset=round(F['dp'],3),shifted_places=dict(n=50,at_or_above_5=0,at_or_above_4=0,largest=3.9,further_100_at_or_above_4=0),width_px=1.45,width_of_copies_95pct_px=[0.81,1.51],other_nights=[o for o in O if o['snr_max_within_0p5arcsec']>-5 and o['snr_at_place']==o['snr_at_place']])
ps(q,P['250601_032153']); J['image_2025_06_01']=q; J['orbit_12_images_test_only']=dict(elements_heliocentric=r5(F['el']),formal_sigma=g3(F['es']),barycentric_icrf_state_au_auday=F['x'],covariance=F['C'],epoch_jd_tdb=2458941.25,chi2=round(F['chi2'],2),numbers=24,parameters=6,p=round(F['p'],2),residual_E_N_arcsec=F['res'])
json.dump(J,open(R+'peak3_final.json','w'),indent=1,default=float)
md=md.replace('| Filter | Mag (AB) | S/N |','| Band | Mag (Pan-STARRS) | Mag (DECam system) | S/N |').replace('|---|---|---|---|---|---|---|---|---|---|---|\n| 170316','|---|---|---|---|---|---|---|---|---|---|---|---|\n| 170316')
a=md.index('- **Brightness.**'); b=md.index('- **S/N** is'); md=md[:a]+'''- **Brightness.** Code B flux, tied two ways, both AB. "Pan-STARRS": 10 to 17 stars on the same chip with PS1 g-r between 0.70 and 1.20, from the DR2 mean PSF magnitudes (bands Pg, Pr, Pi, Pz). These are the values for a report. "DECam system": 41 to 79 Legacy Surveys DR10 point sources of any colour, the values given before. They differ by -0.05 to +0.16 mag because the two filter sets differ. In a straight-line fit over all colours, the PS1 values change by 0.03 mag at most. The aperture values of code A agree with code B within 0.2 mag.
'''+md[b:]
a=md.index('- **DECam 2025-06-01, two r'); b=md.index('- DECam 2025-07-16 r'); md=md[:a]+md[b:]; md=md.replace('**Not reached, and worth getting:**','**Not reached:**')
a=md.index('- I do not know whether these places fall'); b=md.index('- Subaru HSC 2018'); md=md[:a]+'- I do not know whether that place falls on a chip. The NOIRLab archive resets connections from this machine.\n'+md[b:]
a=md.index('- The MPC list of catalogue codes has no entry'); md=md[:a]+'- The Pan-STARRS magnitudes can be reported with the MPC codes `PS1_DR2` and Pg, Pr, Pi, Pz.\n'
s='''## The image of 1 June 2025: no decision

Chip S19 of c4d_250601_032153, r, 90 s, exposure 1392531. Rule: `peak3_prediction_2025.md`. My own prediction was written at 12:50:56 UTC (`peak3_prediction_2025_own.md`), the pixels opened at 12:56. I did not see the other session's number.

**There is a faint source close to the predicted place, but it does not reach S/N 5, so the rule gives no pass.** The image is also too shallow for a fail: thin cloud took about 1.3 mag, and the 5-sigma limit there is r 22.1 to 22.25, not 23.0. **The orbit above stays at 11 images, 2017 to 2024.**

| Check | Result | Rule |
|---|---|---|
| S/N | 4.7 (PSF fit), 4.6 (best within 0.5"), 4.99 (from added copies) | at least 5: **not met** |
| Distance from the rule's place | 0.22" E, 0.06" S | within 0.5": met |
| Brightness | r 22.20 +- 0.22 (DECam), Pr 22.34 +- 0.22 | 21.9 to 22.7: met |
| Width | 1.45 px, stars 1.21 px (20% wider); 95% of equal copies lie in 0.81 to 1.51 px | star-like: agrees, weak test |
| Same place, 12 images of other nights | S/N at most 2.8 | below 3.5: met |
| 50 shifted places at the same distance from the edge | none reaches 4; largest 3.9 (100 further places: none reaches 4) | - |

- Measured: RA 204.1614352, Dec +20.2734550, error 0.111" E, 0.109" N. 72 and 59 Gaia stars. A minus B: -0.021" E, +0.010" N.
- **Measured minus my prediction** (RA 204.1613443, Dec +20.2734523, error 0.047" x 0.035"): **+0.307" E, +0.009" N**, or 2.6 and 0.1 sigma. An offset this large or larger is expected in 4% of cases.
- An object of r 22.3 would show S/N below 5 in this image in about three cases of four. So the weak signal is what the orbit predicts, but it proves little by itself.
- **Test fit with 12 images** (not the final orbit): chi2 19.2 for 24 numbers (p 0.38), a 45.6876 +- 0.0010, e 0.16363, i 27.87784. New residual: +0.253" E, +0.022" N. The elements change by less than their errors.
- No mask came with this chip. I masked only saturated pixels. A cosmic ray under the source cannot be ruled out by a mask; the residual picture shows none.
- Not done: known asteroids on this chip as a control.

'''
if 'no decision\n\nChip' not in md: md=md.replace('## What is uncertain',s+'## What is uncertain')
md=md.replace('Measured from 12:15 to 12:40 UTC.','Measured from 12:15 to 12:40 UTC. Pan-STARRS magnitudes and the 2025 image added at about 13:05 UTC.')
open(R+'peak3_final.md','w').write(md); print(J['image_2025_06_01']['A_minus_B_arcsec'],md[md.index('## Quality'):md.index('## Method')])
