"""Writes the Bok section of the peak 3 page and a Bok paragraph on the page of the S17 object. python css_bok_page.py"""
import json, re; R = '../../results/archive/'; F = '../../results/followup/'
P = F + 'peak3_single_nights.md'; t = open(P).read(); B = json.load(open(R + 'peak3_bok_positions.json')); D = {d['night']: d for d in json.load(open(R + 'peak3_bok.json')) if d['state'] == 'ok'}; o = json.load(open(R + 'peak3_orbit_bok.json')); a = []
for b in B:
    for s in b['singles']:
        if s['sn'] >= 5: a.append(f"| {s['utc'][:21]} | one image, 30 s | {s['ra']:.6f} | {s['dec']:+.6f} | {s['sig']:.2f} | {s['sn']:.1f} | {s['G']:.1f} | {s['offset'][0]:+.2f}, {s['offset'][1]:+.2f} |")
    a.append(f"| {b['utc'][:21]} | **4 images added** | {b['ra']:.6f} | {b['dec']:+.6f} | {b['sig'][0]:.2f} | **{b['snr']:.1f}** | {b['mag']:.1f} | {b['offset'][0]:+.2f}, {b['offset'][1]:+.2f} |")
m = D['2025-03-23']; mo = m['motion']; q = [s['sn'] for s in m['single_images']]; j, w = D['2026-01-14'], D['2026-05-31']; hi = sum(s['controls_as_high'] for s in m['single_images'])
sec = f'''<!-- bok start -->
## Bok 2.3 m telescope: single images of 23 March 2025 show it (added 24 December 2026, evening)

![Bok images of 2025-03-23](../archive/peak3_bok_2025-03-23.png)

The Catalina Sky Survey also uses the Bok telescope on Kitt Peak (station V00, no filter, 30 s). The public archive holds four nights at this object's place.

**2025-03-23: the object stands at the predicted place in each of the four single images, S/N {min(q):.0f} to {max(q):.0f}** (noise scaled to the scatter of 1000 empty places; {hi or 'none'} of the 4 x 1000 empty places is as high). The stack of four has S/N {m['sn']:.1f}, {m['dE']:+.2f}" and {m['dN']:+.2f}" (E, N) from the place predicted by the orbit without Bok or Mt Lemmon.
- **It moves as predicted:** {mo['measured_arcsec_per_h'][0]:.2f}, {mo['measured_arcsec_per_h'][1]:+.2f} arcsec/h (E, N; ± {mo['error']}), predicted {mo['predicted'][0]:.2f}, {mo['predicted'][1]:+.2f}. For a source that stands still chi2 is {mo['chi2_standing_still']:.0f}, for the predicted motion {mo['chi2_moving_as_predicted']:.0f}, for 6 numbers and with the plain fit errors.
- **Nothing is there on two other Bok nights:** S/N {m['other_sn_exact']:.1f}, where a fixed source would give {m['if_fixed_other_sn']:.0f}. The deep Pan-STARRS stacks show S/N 0.9 or less (a fixed source: 5 to 10).
- It has the width of a star. In the stack {m['controls_ge5']} of 1000 empty places reach S/N 5, none reaches {m['sn']:.0f} (highest {m['control_max']:.1f}).
- **The time is right:** three known asteroids (2025 EY9, 2010 GK62, 2021 JJ71; V 21.4 to 22.4) stand within 0.25" of their SkyBoT places in the first and the last image. The last one is fainter than the rule asks for. Header clock and sidereal time agree.
- **Second code:** an independent agent measured the night with its own program (`results/archive/check_css/CHECK.md`, second round): S/N 16.1 in the stack, 9.0 to 11.5 in the four single images, width 1.05 of the stars, chi2 11 for the predicted motion and 189 for none, nothing at the place on the two other nights. Its places agree with ours within 0.05\". No known object is within 15'.
- **When the rule was written.** The first rule was pushed at 15:55 UTC and the place at 16:09, before the pixels. The first reading at 17:32 UTC gave S/N 18.7 and failed condition b (37 of 1000), because the rule did not remove fixed stars from the count in Bok images, and no asteroid of the brighter list was in the field. Change 4 (pushed 17:36 UTC, **after** that reading) uses the other Bok nights to find the fixed stars. With it the night passes. The S/N and the place hardly depend on the change, only the word "passes" does.

**2026-05-31** passes the changed rule as well: S/N {w['sn']:.1f}, {w['controls_ge5']} of 1000 empty places, one asteroid of one in place. It is the newest night. **2026-01-14** has S/N {j['sn']:.1f} at the place and four asteroids of four in place, but fails condition b ({j['controls_ge5']} of 1000; only four poorer images tell where fixed stars are). On **2025-03-21** the object is next to a bright star: not usable.

| Middle (UTC) | Images | RA (deg) | Dec (deg) | Error (") | S/N | G | Minus prediction E, N (") |
|---|---|---|---|---|---|---|---|
''' + '\n'.join(a) + f'''

Errors are 1 sigma on each axis and hold a floor of 0.1", set after the fact from the scatter of the four images. Images: `v00.25mar23.v00_20250323_2a_n19192_01_0001` to `_0004`, `v00.26may31.v00_20260531_2a_n19192_01_0001` to `_0004`. The object is {22.32 - m['G']:.1f} mag brighter here than r 22.4 scaled to the date. The images have no filter and the colour of the object is not known, so this is not a measured change.
The orbit with these two nights and the 11 Mt Lemmon nights stays the same: a {o['elements']['a'][0]:.4f} ± {o['elements']['a'][1]:.4f} au, chi2 {o['chi2_new']:.1f} for 26 new numbers (`peak3_orbit_bok.json`). None of these positions was sent to anyone.
<!-- bok end -->
'''
t = re.sub(r'<!-- bok start -->.*?<!-- bok end -->\n', lambda _: sec, t, flags=re.S) if '<!-- bok start -->' in t else t.replace('<!-- css start -->', sec + '\n<!-- css start -->'); t = re.sub(r'S/N \d+ to \d+ each, moving as predicted', f'S/N {min(q):.0f} to {max(q):.0f} each, moving as predicted', t); open(P, 'w').write(t)
P = F + 's0017_1_3_955_1606_single_nights.md'; t = open(P).read(); D = {d['night']: d for d in json.load(open(R + 's17_bok.json')) if d['state'] == 'ok'}; x, y = D['2026-01-18'], D['2026-02-25']
sec = f'''<!-- bok start -->
## Bok 2.3 m telescope, January and February 2026: a source at the place, not counted
Four images of 30 s a night, no filter (station V00). Read again with change 4 of the rule (made after the first reading): 2026-02-25 S/N {y['sn']:.1f}, {y['dE']:+.2f}" and {y['dN']:+.2f}" from the predicted place, {y['controls_ge5']} of 1000 empty places reach 5. 2026-01-18 S/N {x['sn']:.1f}, {x['dE']:+.2f}" and {x['dN']:+.2f}", but {x['controls_ge5']} of 1000 empty places reach 5, so it fails condition b. An independent agent finds S/N 4.5 and 4.4, so below 5. **Neither night is counted:** no known asteroid brighter than V 22.3 lies in either field, so condition f cannot be tested. The header clock and the sidereal time agree. Nothing fixed lies at either place in the other night or in the Pan-STARRS stacks. The single images are too weak (S/N 2.6 to 4.6) to show the motion: on 2026-02-25 chi2 is {y['motion']['chi2_moving_as_predicted']:.0f} for the predicted motion and {y['motion']['chi2_standing_still']:.0f} for none, for 6 numbers (`s17_bok.json`).
<!-- bok end -->
'''
t = re.sub(r'<!-- bok start -->.*?<!-- bok end -->\n', lambda _: sec, t, flags=re.S) if '<!-- bok start -->' in t else t.replace('<!-- css start -->', sec + '\n<!-- css start -->'); open(P, 'w').write(t)
