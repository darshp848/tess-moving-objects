import json,datetime; J=json.load(open('results/checks/asteroid_control.json')); X=J['after_the_fact']; E={o['image'][4:]:o for o in json.load(open('results/followup/peak3_final.json'))['observations']}
def nm(k): return f"20{k[:2]}-{k[2:4]}-{k[4:6]} {E[k]['utc_mid'][11:19]} {E[k]['filter']}"
import numpy as np
t,e=(np.array([v[k] for v in J["images"].values()]) for k in("dt_s","dt_err_s")); c2=(((t-(t/e**2).sum()/(1/e**2).sum())/e)**2).sum()
s=f"""# Known-asteroid control of the peak 3 images

{datetime.datetime.now(datetime.timezone.utc):%d %B %Y, %H:%M UTC}. Rule: `asteroid_control_rule.md`, pushed 14:33:35 UTC, before any image was opened. Numbers: `asteroid_control.json`. Code: `code/asteroid_control/`. Nothing was sent to anyone.

**Answer.** The times, the site and the two codes hold up. In 10 of the 11 images known asteroids lie where JPL puts them, and the time error is under 5 seconds. For the first exposure of 2021-06-01 there is **no decision**: only three faint asteroids fall on its chips, and the time error is +10.8 +- 6.7 s. That is neither a pass nor a fail. An error of 5 s would move peak 3 by about 0.005"; its position errors are 0.025" to 0.11".

## Result by the rule
| Check | Result | Limit | |
|---|---|---|---|
| Median offset E, N ({J['all']['n']} measurements of 43 asteroids) | {J['all']['median_E_N'][0]:+.3f}", {J['all']['median_E_N'][1]:+.3f}" | 0.05" | pass |
| chi2 of all offsets | {J['all']['chi2']:.0f} for {J['all']['n_numbers']} numbers, p {J['all']['p']:.2f} | p above 0.01 | pass |
| Robust scatter of offset/error | {J['all']['robust_scatter_of_pull']:.2f} | 0.6 to 1.5 | pass |
| Images | 10 pass, 1 no decision, none fails | | |
| Negative control | clear in all 11 | above 5 s and 3 errors | pass |
| Places for the centre of the Earth | off by 1.4" to 6.9" (Makemake, far away: 0.14") | far off | pass |

## Per image
Time error: plus means the true middle was later than our time. "Shifted" is the negative control: the same against JPL places half an exposure later.

| Image (middle, UTC) | Asteroids | Time error (s) | Verdict | Shift put in (s) | Shifted, measured again (found) | Shifted, by arithmetic, all asteroids |
|---|---|---|---|---|---|---|
"""
for k,v in J['images'].items():
    l=v['late']; c=X['control_arithmetic'][k]; s+=f"| {nm(k)} | {v['n']} | {v['dt_s']:+.1f} +- {v['dt_err_s']:.1f} | **{v['verdict']}** | {-l['shift_s']:.1f} | {l['dt_s']:+.1f} +- {l['dt_err_s']:.1f} ({l['n_found']}) | {c['dt_s']:+.1f} +- {c['err']:.1f} |\n"
s+=f"""
In the long exposures some asteroids are more than 3 pixels from the shifted place, so the codes find nothing there. That is itself a clear failure of the shifted time. The rule did not say how to count it, so the last column gives plain arithmetic for all asteroids. It was added after the result.

## What does not fit perfectly
- **The errors in the table are somewhat too small.** The 11 time errors scatter more than they should (chi2 {c2:.0f} for 10). About 2 s of extra scatter per image explains it. With 2 s added to every error, the ten passes still pass.
- **2017-03-29, g against r.** The same five asteroids in two exposures 105 s apart, so JPL's errors cancel: r minus g is {X['pairs']['170329_051349 to 170329_051504']['second_minus_first_s']:.1f} +- {X['pairs']['170329_051349 to 170329_051504']['err']:.1f} s. In g they lie 0.036" west of the JPL places. I do not know why. The colour of the asteroids does not explain it: that effect runs almost north-south here. Uneven cloud during the exposure could, but I did not test it. A place shift and a time shift cannot be told apart, because all these asteroids move alike. For peak 3 it means at most 0.04" in an image whose error is 0.108".
- **2018-03-14, r then g:** g minus r is {X['pairs']['180314_062626 to 180314_062753']['second_minus_first_s']:+.1f} +- {X['pairs']['180314_062626 to 180314_062753']['err']:.1f} s from three asteroids. Same remark.
- **A small common shift.** All images together give {X['extra_scatter_s_plain'][1]:+.1f} +- {X['extra_scatter_s_plain'][2]:.1f} s with the extra scatter. That is not significant. It would move peak 3 by about 0.001".
- Largest single miss: 2002 NR12 in the g image of 2017-03-29, 0.051" W, 3.9 errors.

Nothing was corrected.

## What this covers and what it does not
- Covered: header time, exposure length, reading of the middle of the exposure, site, Gaia star fit, both codes, on other chips of the same exposures.
- **No asteroid is on the chip of peak 3 itself in any image.** The clock is shared; the star fit of that one chip is not tested here.
- The first exposure of 2021-06-01 rests on V 21.8 to 22.1 asteroids. The second, 3.7 minutes later with the same camera, passes. By itself the first image only says that the time error is probably between -3 and +24 s (two errors); 24 s would move peak 3 by about 0.02".
- The site is tested to a few hundred kilometres. W84 and 807 cannot be told apart.
- The asteroids are brighter than peak 3 in most images, trailed, and less red. Errors for faint sources were tested with added copies (60 per asteroid), not with the asteroids.
- Not tested: the six older nights (SDSS, Pan-STARRS) and the image of 2025-06-01.
- JPL's errors are taken as given. The same asteroid in two exposures of one night shares its JPL error, so the pairs are not fully independent.
- For the 2021 images I had a hint before opening them: four asteroids are in the DR10 catalogue at the JPL place (see the rule).

## Thrown out
Before pixels: 29 of 83 asteroid-image pairs with a JPL place, for a catalogued neighbour or a JPL error above 0.1". After pixels, two:
- Makemake, 2017-05-22: neither code found it. JPL's place is at x = 2034 on that chip, where the usable area ends (19 good columns to its left, none to its right). A chip edge, not an offset.
- 2006 BS46, 2018-03-14 r: flagged pixels in the trail. It would have given +4.9 +- 2.9 s.

## Per asteroid
Offsets are measured minus JPL, in arcsec. Errors include JPL's. A - B is code A minus code B.

| Image | Asteroid | Chip | V | S/N | Trail | RA, Dec offset | Error | A - B | Along, across motion | Time error (s) |
|---|---|---|---|---|---|---|---|---|---|---|
"""
for r in J['rows']:
    if 'dt_s' in r: s+=f"| {r['image']} | {r['asteroid']} | {r['chip']} | {r['V']:.1f} | {r['snr']:.0f} | {r['trail_arcsec']:.2f} | {r['offset_E_N'][0]:+.3f}, {r['offset_E_N'][1]:+.3f} | {r['error_E_N'][0]:.3f}, {r['error_E_N'][1]:.3f} | {r['A_minus_B'][0]:+.3f}, {r['A_minus_B'][1]:+.3f} | {r['along']:+.3f}, {r['across']:+.3f} | {r['dt_s']:+.1f} +- {r['dt_err_s']:.1f}{' (thrown out: '+', '.join(r['thrown_out'])+')' if r['thrown_out'] else ''} |\n"
    else: s+=f"| {r['image']} | {r['asteroid']} | {r['chip']} | {r['V']:.1f} | | | not found: chip edge | | | | |\n"
s+="""
## How the middle of the trail was taken
Code A uses a symmetric Gaussian window widened by the trail length. Code B fits the star shape of the chip smeared along the JPL motion and centred on its middle. Copies with the same trail, added at blank places, come back with a median shift of at most 0.021" (faint ones) and mostly far less. Both codes agree to 0.045" or better on every asteroid.
"""
open('results/checks/asteroid_control.md','w').write(s)
