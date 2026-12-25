"""Join raw outputs and the reviewer's verdicts. usage: combine.py scratch out.json"""
import json,sys,glob
S,O=sys.argv[1:]
E={e['id']:e for f in sorted(glob.glob(S+'/r[1-5].json')) for e in json.load(open(f))}
on=[o for f in sorted(glob.glob(S+'/o?.json')) for o in json.load(open(f))]; m11=json.load(open(S+'/m11x.json'))
V={'M01':('seen',''),'M23':('not seen','nothing at S/N 3 or more within 3 arcsec'),'M02':('not seen','only a peak of S/N 3.0 at 2.9 arcsec, below 3.5; the stack has a fixed source there in all bands'),'M31':('seen',''),
'M03':('seen','mask value 128 (pixels that differ between exposures) covers the source; I did not treat it as a defect'),
'M04':('weak','the DR10 r stack has S/N 7 at this place, but that stack holds the exposures of this same night (414276 to 414279 are listed); the source is also present in 414277 and 414279; absent in two other nights and in the g, i, z stacks; one of the two nights is deep enough for S/N 5'),
'M28':('not seen','nothing at S/N 3 or more within 3 arcsec'),'M07':('not seen','nothing at S/N 3 or more within 3 arcsec'),'M10':('seen',''),'M24':('seen','S/N just over 5'),
'M18':('seen',''),'M11':('not seen','rule 4 as written: a faint fixed source (about 24.2 to 24.5 in g and r stacks, S/N 4 to 5; also S/N 4.4 on 2017-03-02) lies about 0.45 arcsec from it. But the source in this image is about 4 times brighter than that, and it is also in 286350 and 286351 of the same night, drifting west. So a real extra source is in the image; its position may be pulled by the faint fixed one'),
'M19':('not seen','nothing at S/N 3 or more within 3 arcsec'),'M06':('not seen','only a peak of S/N 3.7 at 3.0 arcsec, a fixed source in the g, r and z stacks'),'M16':('seen','other nights: one z image and the stack are deep enough, one z image is not; a second peak of S/N 3.3 is ignored'),
'M09':('seen',''),'M14':('not seen','nothing at S/N 3 or more within 3 arcsec'),'M15':('not seen','nothing at S/N 3 or more within 3 arcsec'),'M33':('seen','tie to Gaia rests on 10 stars, first order')}
out=[]
for k in sorted(E):
    e=E[k]; e['reviewer_label'],e['reviewer_reason']=V[k]; e['other_nights_single_images']=[o for o in on if o['id']==k]; out.append(e)
json.dump(dict(made='25 December 2026, before the reviewer opened the numbers of the session',status='Made by an AI program. No astronomer has checked it. Nothing was sent to anyone.',
 method='Aperture photometry, radius 0.68 FWHM, sky annulus 3 to 5 FWHM. S/N = aperture flux over the scatter of the same aperture at up to 400 blank places near by. Centroid = Gaussian-window first moment, iterated. Tie to Gaia DR3 moved to the date, polynomial order 1 to 3 by leave-one-out scatter. Error = planted-copy centroid scatter, tie error and floor (0.02 CFHT, 0.03 DECam). Magnitude from Pan-STARRS DR2 mean PSF magnitudes, same aperture, no color term. Sources from S/N 3 are listed.',
 seen_by_accident='nothing',places=out,M11_same_night=m11),open(O,'w'),indent=1)
for e in out: print(e['id'],e['reviewer_label'],[(s['snr'],s['ra_deg'],s['dec_deg'],s['mag']) for s in e['sources']],len(e['other_nights_single_images']))
