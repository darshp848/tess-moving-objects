"""python refloor/light_summary.py : V - T and the gain of the fixed template from refloor/light_*.json"""
import json, glob, numpy as np
O = [dict(o, f=f"s{d['sector']:04}_{d['cam']}_{d['ccd']}") for f in sorted(glob.glob('refloor/light_*.json')) for d in [json.load(open(f))] for o in d['objects'] if 'fixed' in o]; O = list({(o['f'], o['name']): o for o in O}.values())
m = lambda v: f"n {len(v)}, median {np.median(v):.2f} +- {1.253 * 1.4826 * np.median(abs(v - np.median(v))) / np.sqrt(len(v)):.2f}, scatter {1.4826 * np.median(abs(v - np.median(v))):.2f}" if len(v) else 'none'
print('objects on the chip', len(O), 'fields', sorted({o['f'] for o in O}))
for t, c in (('fixed S/N 7 or more', lambda o: o['fixed'] >= 7), ('all with V under 21.5', lambda o: o['V'] < 21.5), ('V 21.5 to 22.5, S/N 7 or more', lambda o: o['V'] >= 21.5 and o['fixed'] >= 7), ('all, S/N 3 or more', lambda o: o['fixed'] >= 3)): print('V - T,', t, ':', m(np.array([o['VT'] for o in O if c(o) and 'VT' in o])))
g = np.array([2.5 * np.log10(o['fixed'] / o['base']) for o in O if o['base'] > 5 and o['fixed'] > 0]); print('gain fixed over base, mag, base over 5:', m(g), 'S/N 5 to 15:', m(np.array([2.5 * np.log10(o['fixed'] / o['base']) for o in O if 5 < o['base'] < 15])))
print('V under 21.5 with S/N under 7:', [(o['name'], o['V'], o['fixed']) for o in O if o['V'] < 21.5 and o['fixed'] < 7]); [print(o['f'], o['name'], o['V'], o['px_day'], o['base'], o['fixed'], o.get('VT')) for o in O]
