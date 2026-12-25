"""Added after the reviewer's report: main test with whole groups of new nights left out, and brightness against the reported r magnitudes. groups_out.py A11|A14"""
import sys, json; from link import *
R = [('all five Pan-STARRS images', NI == '', 'F51'), ('both 2013 nights', (YR > 2013) & (YR < 2014) & new, None), ('all of 2020 and 2021', (YR > 2020) & new, None)] if OB == 'A14' else [('all early CFHT images (2012)', (YR < 2015) & new & np.array([p['stn'] == 'T14' for p in P]), None), ('all CFHT images of 2017', (YR > 2017) & (YR < 2018) & new, None), ('all new early images', early & new, None), ('all new late images', late & new, None)]
o = {}
for n, m, s in R:
    if s: m = np.array([p['stn'] == s for p in P])
    q = region((old | new) & ~m, early); o[n] = q; print(OB, 'without', n, 'long', q['long'], 'short', q['short']['half_length'], 'zero inside', q['zero_inside'], flush=True)
# brightness: Gaia-G-like scale at 1 au and zero phase, IAU H-G with G = 0.15
z = solve(old | new); T = sky(z['x'], EP, JD, O)[0]; f = orbit(z['x'], EP, JD.min() - 1, JD.max())
mag = {p['image']: (p['magnitude_on_Gaia_G_scale'], p['limit_5sigma'], p['band']) for p in json.load(open('second/positions.json'))['positions']}
H = {}
for i, p in enumerate(P):
    X = f(JD[i] - T[i, 2] / CL)[0, :3]; sun = K[0, 10].compute(JD[i]) / AU; r = np.linalg.norm(X - sun); d = X - O[i]; D = np.linalg.norm(d); a = np.arccos((X - sun) @ d / r / D); ph = .85 * np.exp(-3.33 * np.tan(a / 2)**.63) + .15 * np.exp(-1.87 * np.tan(a / 2)**1.22); red = 5 * np.log10(r * D) - 2.5 * np.log10(ph); H[i] = red
ref = [mag[p['image']][0] - H[i] for i, p in enumerate(P) if p['image'] in mag and p['stn'] == 'T14' and mag[p['image']][2] == 'r']
rr = [float(l.split('|')[11]) - H[i] for i, p in enumerate(P) for l in open(R_PSV) if '|' + p['image'] + '|' in l and l.split('|')[13] == 'Pr' and l.split('|')[11]] if (R_PSV := 'assistant/report/mpc-final/TMO%s.psv' % OB) else []
h = np.median(ref) if ref else np.median(rr); print('H from', 'CFHT r, Gaia-like scale' if ref else 'reported r (Pan-STARRS scale)', round(float(h), 2)); o['brightness'] = []
for i, p in enumerate(P):
    if p['image'] in mag: m, l, b = mag[p['image']]; e = h + H[i]; a = dict(image=p['image'], band=b, measured=m, expected=round(float(e), 2), sn_expected=round(float(5 * 10**(.4 * (l - e))), 1), sn_measured=round(float(5 * 10**(.4 * (l - m))), 1)); o['brightness'].append(a); print('  ', p['utc'][:10], p['stn'], a)
json.dump(o, open(f'second/groups_out_{OB}.json', 'w'), indent=1)
