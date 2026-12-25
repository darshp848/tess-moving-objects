"""Brightness, absolute magnitude and size range for the twelve objects, from the magnitudes in the published position files."""
import collections, glob, json, os
import numpy as np
import orbits as o

fit = json.load(open(os.path.join(o.HERE, 'orbits_fit.json'))); out = {}
RED = {'r', 'Pr', 'Sr', 'R'}; BETA = 0.14; VR = 0.2   # V - r = 0.42 (g - r) - 0.004 (Lupton 2005, SDSS); median g - r of the six objects with both bands is 0.5
for name, f in sorted(fit.items(), key=lambda kv: int(kv[0][1:])):
    obs = o.read(sorted(glob.glob(os.path.join(o.HERE, 'psv', f['trkSub'] + '*.psv')))); T = obs['jd']
    st = o.propagate(np.array(f['state']), o.T0, T); sun = o.SPL(T)[:, o.SUN]; h = st[:, :3] - sun; d = st[:, :3] - obs['pos']; s = obs['pos'] - sun
    rh, dl = np.linalg.norm(h, axis=1), np.linalg.norm(d, axis=1); ph = np.rad2deg(np.arccos((h * d).sum(1) / rh / dl))
    bands = [q['band'] for q in obs['rows']]; mag = np.array([float(q['mag']) if q['mag'] else np.nan for q in obs['rows']])
    red = np.array([b in RED for b in bands]) & np.isfinite(mag); H = mag - 5 * np.log10(rh * dl) - BETA * ph
    e = o.ROT @ (d / dl[:, None]).T; lat = np.rad2deg(np.arcsin(e[2])); out[name] = dict(bands=dict(collections.Counter(b for b, m in zip(bands, mag) if np.isfinite(m))), rh_min=float(rh.min()), rh_max=float(rh.max()), n_red=int(red.sum()),
        ecl_lat=[float(lat.min()), float(lat.max())])
    if red.any():
        r = float(np.median(mag[red])); Hr = float(np.median(H[red])); D = [1329 / np.sqrt(p) * 10 ** (-(Hr + VR) / 5) for p in (0.25, 0.04)]
        out[name] |= dict(r=r, r_spread=float(np.std(mag[red])), Hr=Hr, D_km=D)
    q = out[name]; print(name, q['bands'], 'r', round(q.get('r', np.nan), 2), '+-', round(q.get('r_spread', np.nan), 2), 'Hr', round(q.get('Hr', np.nan), 2), 'D', [round(x) for x in q.get('D_km', [])], 'rh %.1f-%.1f' % (q['rh_min'], q['rh_max']), 'lat %.0f..%.0f' % tuple(q['ecl_lat']))
json.dump(out, open(os.path.join(o.HERE, 'derived.json'), 'w'), indent=1)
