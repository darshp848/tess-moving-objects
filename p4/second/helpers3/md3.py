import os, json
B = os.path.dirname(os.path.abspath(__file__)); res = json.load(open(B + '/../measured3.json'))
def nights(s): return ', '.join('%s %s %.1f' % (z['utc_mid'][:10], z['band'], z['sn_1p0']) + ('' if z['deep_enough'] else ' (too shallow)') for z in s['other_nights'])
T = ['| id | image | UTC middle | result | RA | Dec | error RA, Dec (arcsec) | S/N | mag | width | ratio | other nights: S/N within 1 arcsec |', '|' + '---|' * 12]
R = ['| id | RA | Dec | S/N | mag | width | ratio | reason |', '|' + '---|' * 8]; I = ['| id | image | UTC middle | Gaia stars | scatter RA, Dec (arcsec) | tie error (arcsec) | star FWHM (arcsec) | 3.5 limit mag |', '|' + '---|' * 8]
for r in res:
    a = [s for s in r['sources'] if s['accepted']]; b = [s for s in r['sources'] if s['sn'] >= 5 and not s['accepted']]
    for s in a: T.append('| %s | %s | %s | accepted | %.7f | %.7f | %.3f, %.3f | %.2f | %.2f | %.2f | %.2f | %s |' % (r['id'], r['name'], s.get('utc_mid', r['utc_mid']), s['ra'], s['dec'], *s['err_total_arcsec'], s['sn'], s['mag_gaiaG_scale'], s['width_rel_stars'], s['axis_ratio'], nights(s)))
    if not a:
        n = 'nothing accepted; ' + ('region is off this frame (centre at pixel x %.0f, y %.0f)' % tuple(r['place_pixel_xy_0based']) if r.get('note') else 'highest S/N %.2f, %d source(s) of 5 or more, all rejected (3.5 limit mag %.2f)' % (r['sources'][0]['sn'], len(b), r['limit_3p5_mag']))
        T.append('| %s | %s | %s | %s |' % (r['id'], r['name'], r['utc_mid'], n) + ' |' * 8)
    for s in b: R.append('| %s | %.6f | %.6f | %.1f | %.2f | %.2f | %.2f | %s |' % (r['id'], s['ra'], s['dec'], s['sn'], s['mag_gaiaG_scale'], s['width_rel_stars'], s['axis_ratio'], s['reason']))
    I.append('| %s | %s | %s | %s | %s | %s | %s | %s |' % (r['id'], r['name'], r['utc_mid'], r['gaia_n'], ', '.join('%.3f' % v for v in r['gaia_scatter_arcsec']), r['tie_error_at_place_arcsec'], r.get('star_fwhm_arcsec'), r.get('limit_3p5_mag')))
open(B + '/tables.txt', 'w').write('\n'.join(T) + '\n@@\n' + '\n'.join(R) + '\n@@\n' + '\n'.join(I))
open(B + '/../SECOND3.md', 'w').write('''# Second, blind measurement of 24 regions on older images (R51 to R74)

Date: 25 December 2026. The measurer was not told which regions hold something, or what object this is about. Only the files of this folder were read. Nothing was sent to anyone. A source accepted here passed fixed rules on one image. It is not a confirmed object.

## What was done
- `round3/measure3.py` is the same program with a radius of 25 arcsec and two new readers. Detection, centroid, planted copies and limits are as before.
- CFHT 12K reader: only the data section is used, 1.6 electrons per ADU as given in the task (the header says 2.1), pixels above 54000 ADU are flagged (90% of 60000). The time is the start in UTC plus half of the exposure.
- SDSS reader: nanomaggies are turned into electrons with the median calibration of the frame and the gain of that camera column from the SDSS data model. The six gains were checked against the SDSS page for frame files. The time follows the row, as given in the task. In the table the time of an accepted SDSS source is for its own row. Other times are for the row of the region centre.
- Two small changes to the program: the box for the noise grows with the radius (1.6 times the radius, for CFHT 41 arcsec to each side), and planted copies whose stamp would leave the frame are skipped.
- The Gaia tie uses proper motions carried back to 2000 or 2001. The header maps were off by less than 3 pixels.
- Every source of S/N 5 or more was read on 2 to 4 DECam chips of other nights (g or r, 2017 to 2018 for all but a few), in Pan-STARRS DR2 and in the Legacy Surveys DR10 catalogue. One S/N map was made per chip and region and read at each place. A Gaia star within 1.0 arcsec at the date of the image also counts as fixed.
- Without a flag map, saturated pixels are flagged by the reader. A cosmic ray is judged by the width rule. The number `sharpness` in `measured3.json` (brightest pixel against its 8 neighbours) is given for a check. It had no fixed limit and rejected nothing.

## Result by region
Errors are the total error (centroid from 60 planted copies, plus the Gaia tie). Magnitudes are on the Gaia G scale, without a colour term. Width is relative to the stars.

''' + '\n'.join(T) + '''

## Rejected sources of S/N 5 or more

''' + '\n'.join(R) + '''

## Image numbers

''' + '\n'.join(I) + '''

## Doubts
- R65 (S/N 5.80, ratio 2.04) and R70 (S/N 5.05) are weak. No other region of this list shows a source at the same place. R65 passes its shape only through planted copies (300 copies, ratio 1.07 to 3.59). A weak cosmic ray or a noise peak is not excluded. In the six SDSS frames the same filter finds no negative peak of 5 or deeper, so pure noise at this level is rare.
- R72 (S/N 5.18) also needs the planted copies: its width of 1.45 is above 1.40 (copies: 0.39 to 1.84).
- R56 holds a peak of S/N 5.72 at 329.22759, -7.61983. It has no counterpart on other nights. It is rejected by its width: 0.44, where the copies give 0.46 to 2.60. It lies within 0.4 arcsec of the accepted sources of R53 and R72.
- R73 holds a peak of S/N 7.09 at 328.68586, -8.54311. It has no counterpart on other nights. It is rejected by its width: 0.52, where the copies give 0.63 to 1.45. It lies within 0.4 arcsec of the accepted sources of R55 and R66.
- R67 and R71 are 0.16 arcsec apart in RA, on two images 3.3 minutes apart. The error of each is about 0.02 arcsec.
- R67 and R71: Legacy DR10 has a faint source 1.7 to 1.8 arcsec away (g 25.6, r 25.0, z 24.5). For R67 it is 2.53 mag below the source in z, just past the limit of 2.5. With a slightly fainter reading R67 would be rejected.
- R53, R56, R65 and R72: only two DECam chips of other nights hold these places well inside the chip. Both are deep enough.
- No DECam i-band image was used for the i frames. g and r stand in.
- R57 and R58 lie off their frames. Nothing can be said about them.
- R55, R66, R70 and R73 lie near the lower edge of the frame. The accepted sources there are 75 pixels or more from the edge.
- The other nights are 16 to 18 years later. A star with a large motion that is not in Gaia could pass as a source that is gone.
- One image cannot show that a source moves. Known minor planets were not checked, to keep the measurement blind.
''')
