"""Builds the section on the extra objects and the archive rows from the result files."""
import json, os
S = '/tmp/claude-0/s/710951617327/scratchpad/'; R = 'results/archive/'; T = open(S + 'extra_table.md').read(); q = {n: json.load(open(R + f'{n}_css.json')) for n in ('a14', 'a11', 'a13', 'a5', 'a4') if os.path.exists(R + f'{n}_css.json')}
def s(n, w='Mt Lemmon only'): return next(a for a in q[n]['sums'] if a and a['which'] == w)
NP = {n: len(json.load(open(R + f'{n}_css_positions.json'))) for n in q if os.path.exists(R + f'{n}_css_positions.json')}
YR = lambda n: (lambda y: y[0][:4] + ' to ' + y[-1][:4])(sorted(d['night'] for d in q[n]['nights'] if d.get('in_sum')))
part = lambda n, tot: '' if sum(d['state'] == 'ok' or 'fewer' in d['state'] or 'error' in d['state'] for d in q[n]['nights'] if not d.get('wrong_time')) >= tot else ' (not all nights read, see the page)'
def sect():
    x = '''## Extra: more objects in the Mt Lemmon images
Not part of this session's task. Time was left, and the advice of 17:55 UTC on `lead` asked for it. Same program and conditions. Rules and places were pushed before the pixels (`RULES.txt`, from 17:57 UTC). **A second code, on part of the nights, sees A11, A14, A13 and A5. For A4 it finds light at the place, but less than its rule asks. A21 rests on one code.** All nights, places and doubts: `results/followup/extra_mt_lemmon.md`.

''' + T + '''

- **What the sum means:** the light at the places predicted by the orbit, added without any search. "Expected" is what the depth of the images and the known brightness give.
- **By the letter of the rule** ("no shifted set as high") an object fails if one shifted place falls on a bright source on a single night. That happens for A11 (2021-12-01), A5 (2020-01-27) and A4, so by the letter these three fail that clause. Both counts are given. The second one leaves out shifted places on which one night holds more than 15 sigma. This was chosen after the fact.
- **A11: the orbit of `survey-e` drifts.** Its place is about 3.9" too far west in January 2026 and 5.7" in January 2027. The orbits fitted here in steps (`a11_orbit_step2.json`, `a11_orbit_step3.json`) were pushed before the nights they predict. For any later search use `a11_orbit_all.json` (a 54.334 ± 0.008 au) or the table `a11_finding_2027.csv` (error 0.4" x 0.2" in January 2027).
- **A11 at the Bok telescope, 23 January 2025:** S/N 7.0 in four images of 30 s, 0.27" from the predicted place. Not counted, because the peak was seen before this place was made and no other Bok night shows the field.
- **Independent check of A11 and A14** (an agent, own code, own rule before its pixels, nights chosen without knowing our results; `results/archive/check_css/ROUND3.md`): A11 S/N 12.3 from 6 nights (11.0 expected), A14 S/N 12.4 from 10 nights (13.4 expected), light positive on every night, none of 20,000 shifted sets as high. For A14 the motion inside the nights is shown at about 4.6 sigma, for A11 not (1.8). It used our orbit program for the places.
- **Independent check of A13 and A5** (same way, 13 nights each; `ROUND4.md`): A13 S/N 11.7 (12.6 expected), A5 S/N 13.0 (13.9 expected), light positive on every night, none of 20,000 shifted sets as high. The same sky on other nights gives nothing. The motion inside the nights is not shown at the limit of 3 sigma set before (2.8 and 2.9; this test is weak at this brightness). A13 on 2022-01-21 is twice as bright as expected, cause unknown.
- **A11, one set not trusted:** two images of 2025-10-01 are much too bright. The rule does not exclude them. Without them the sum is 30.1 (26.0 expected).
- **A4, not fully confirmed:** 42 nights give S/N 13.0, but 15.9 is expected, and the nights differ by more than the noise allows. The second code gets S/N 5.8 from 12 nights where 8.4 is expected (share 0.68 ± 0.12; `ROUND5.md`), which fails its rule on brightness. Light at the place is likely. That it is A4 at r 22.45 is not shown.
- **A5 and A4 were read after the final file of 18:39 UTC** (A5: the last 18 nights), at places pushed before and with the same rule.
- **A5:** later places come from DECam places of 2015 to 2023, not from the ZTF orbit, which drifts too.
- **A21:** undecided, only one usable night.
- Not tried: A8 (TESS and ZTF disagree by 11"), A9 and A16 (places not known well enough for a sum without a search), A26 (too far south).

'''
    return x
def finds():
    v = dict(a11='FINDINGS, A11, "One TESS sector only" and the ground part', a14='FINDINGS, A14', a13='FINDINGS, A13', a5='FINDINGS, A5', a4='FINDINGS, A4'); o = []
    for n in ('a11', 'a14', 'a13', 'a5', 'a4'):
        if n not in q or n not in NP: continue
        a = s(n); o.append(f'- **{v[n]}.** Can add: "{a["nights"]} Mt Lemmon nights of {YR(n)}, which played no part in its {"first " if n == "a11" else ""}orbit, added at the predicted places{" (from 2023 on predicted from the earlier of these nights)" if n == "a11" else ""}, give S/N {a["sn"]:.1f} where {a["expected_sn"]:.1f} is expected{" (30.1 where 26.0 is expected without one set of images that is too bright)" if n == "a11" else ""}; the light is positive on {a["positive"]} of {a["nights"]} nights, and {NP[n]} {"passes" if str(NP[n]) == "1" else "pass"} alone. ' + ('A second code on fewer nights agrees (S/N ' + dict(a11='12.3 from 6', a14='12.4 from 10', a13='11.7 from 13', a5='13.0 from 13')[n] + ' nights)."' if n in ('a11', 'a14', 'a13', 'a5') else 'A second code finds S/N 5.8 from 12 nights where 8.4 is expected, too faint for its rule, so this is likely but not fully confirmed."') + (' The two further TESS sectors of A11 are the result of branch `refloor`, not of this session.' if n == 'a11' else ''))
    return '\n'.join(o) + '\n'
