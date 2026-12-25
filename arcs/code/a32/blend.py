"""Rule 4: strongest fixed light within 3 arcsec of the place in frames of other nights, with its magnitude and distance. usage: blend.py image night ..."""
import sys, os, json, pickle, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import m1; sys.modules['__main__'].PSF = m1.PSF; W = m1.W; o = json.load(open(W+f'out/{sys.argv[1]}.json')); R = []
for k in sys.argv[2:]:
    f = pickle.load(open(W+f'out/{k}.pkl', 'rb')); e = m1.empty(f, o['ra'], o['dec'], 3.); e2 = m1.empty(f, o['ra'], o['dec'], 2.); z = (f.get('zp') or {}).get('zp'); mg = lambda v: z-2.5*np.log10(v['sn_max']*v['sd'])
    r = dict(night=k, sn_2=e2['sn_max'], at_2=e2['at'], mag_2=mg(e2), sn_3=e['sn_max'], at_3=e['at'], mag_3=mg(e)); R.append(r); print(sys.argv[1], {a: (round(b, 2) if isinstance(b, float) else b) for a, b in r.items()}, flush=True)
json.dump(R, open(W+f'out/blend_{sys.argv[1]}.json', 'w'), indent=1, default=float)
