"""Rule 3: highest star-shape S/N within 1.0 arcsec of the measured places in frames of other nights, and what the object would reach there (planted flux from the magnitude).
usage: empt.py out.json image,image,... night-image ..."""
import sys, os, json, pickle, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import m1; sys.modules['__main__'].PSF = m1.PSF; W = m1.W; R = {}
for a in sys.argv[2].split(','):
    o = json.load(open(W+f'out/{a}.json')); R[a] = []
    for k in sys.argv[3:]:
        f = pickle.load(open(W+f'out/{k}.pkl', 'rb')); e = m1.empty(f, o['ra'], o['dec']); z = f.get('zp') or {}; j = json.load(open(W+f'out/{k}.json'))
        e.update(night=k, start=j['start'], band=j['band'], fwhm=j['fwhm'])
        if e.get('sd') and z.get('zp') and o.get('mag'): e['lim5'] = float(z['zp']-2.5*np.log10(5*e['sd'])); e['same_mag_sn'] = float(10**(-.4*(o['mag']-z['zp']))/e['sd'])
        R[a].append(e); print(a, k, j['start'][:16], j['band'], {q: (round(v, 2) if isinstance(v, float) else v) for q, v in e.items() if q in ('on_chip', 'edge', 'sn_max', 'at', 'sn0', 'width', 'lim5', 'same_mag_sn')}, flush=True)
json.dump(R, open(W+'out/'+sys.argv[1], 'w'), indent=1, default=float)
