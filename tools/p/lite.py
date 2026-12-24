"""Field geometry from the pushed JSON files only: no image cube is needed.

`collect()` reads results/part-*/s*.json from every remote branch. `Lite` rebuilds what `tools/c/from_peak.convert` needs:
the WCS of the reference frame (first good frame after a third of the sector, as in search/load.py) and the time span.
Mid time `tref` is in the JSON; the first bin time is solved from the track ends that the search saved with each peak.
Reversed peaks become forward tracks through the same place with the same velocity turned round (as in search/chance.py).
"""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.optimize import minimize_scalar
R = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R), str(R / 'tools' / 'c')]
from search import geom, load, known
import link, ephem
C = R / 'data' / 'linker'; C.mkdir(parents=True, exist_ok=True); geom.ROOT.mkdir(exist_ok=True)
git = lambda *a: subprocess.run(['git', *a], cwd=R, capture_output=True, text=True).stdout
NAME = re.compile(r'results/part-(\w+)/(s\d{4}_\d_\d)(_slow)?\.json$')
BRANCHES = None


def branches(): return [b for b in git('branch', '-r', '--format=%(refname:short)').split() if '/' in b and not re.search('gaia|HEAD|/main$|/linker$', b)] + ['HEAD']


SNAP = C / 'snap.json'; PINNED = False


def collect():
    """{(field, mode): dict(json, src)}; the same file on several branches counts once, a field's owner branch first."""
    out = {}
    if PINNED:                                               # the lists of the run that is being published, not newer ones
        out = {tuple(k.split('|')): v for k, v in json.loads(SNAP.read_text()).items()}
        for o in out.values(): o['json'] = json.loads((C / f"{o['sha']}.json").read_text())
        return out
    own = {'a': 'hj', 'b': 'bdm', 'c': 'cen', 'gates': '', 'epoch2': '', 'p': 'p'}
    for b in sorted(branches(), key=lambda b: (b != 'origin/lead', b)):
        for l in git('ls-tree', '-r', b, 'results').splitlines():
            m = NAME.search(l)
            if not m or m[1] == 'check': continue
            k = (m[2], 'slow' if m[3] else 'fast'); sha = l.split()[2]
            home = b == 'origin/lead' if not own.get(m[1]) else b[-1] in own[m[1]] and 'survey-' in b
            if k in out and not (home and not out[k]['home']): out[k]['also'] += [b] if out[k]['sha'] != sha else []; continue
            out[k] = dict(sha=sha, src=b.replace('origin/', ''), part=m[1], home=home, also=[])
    for k, o in out.items():
        f = C / f"{o['sha']}.json"
        if not f.exists(): f.write_text(git('cat-file', '-p', o['sha']))
        o['json'] = json.loads(f.read_text())
    return out


def refhdr(s, c, k):
    f = C / f'ref_{s:04}_{c}_{k}.json'
    if f.exists(): return json.loads(f.read_text())
    K = load.frames(s, c, k); n = len(K)
    for j in range(n // 3, n):
        h = known.header1(known.get(known.S3 + K[j], headers={'Range': 'bytes=0-287999'}).content)
        if h is not None and not int(h['DQUALITY']) & load.BADBITS and 'SIP' in str(h.get('CTYPE1')): break
    o = dict(wcs=h.tostring(sep='\n'), key=K[j], n=n, t0=known.key_btjd(K[0]), t1=known.key_btjd(K[-1])); f.write_text(json.dumps(o)); return o


class Lite:
    def __init__(self, J, mode):
        s, c, k = J['sector'], J['cam'], J['ccd']; H = refhdr(s, c, k); self.meta = dict(sector=s, cam=c, ccd=k, wcs=H['wcs']); self.w = load.get_wcs(self.meta); self.mode = mode; self.tref = J['tref']; self.J = J
        self.obs = geom.observer(np.array([H['t0'] - .5, H['t1'] + .5])); P = [(1, h) for h in J['peaks']['fwd']] + [(-1, h) for h in J['peaks']['rev']]; self.miss = 0.; half = (H['t1'] - H['t0']) / 2; self.tiles = {}
        P = sorted(P, key=lambda q: -np.hypot(q[1]['vx'], q[1]['vy']))[:8]
        def err(L, full=False):
            t = np.array([self.tref - L, self.tref, self.tref + L]); e = []
            for sg, h in P: T = geom.Tile(self.w, h['tx'] + 128, h['ty'] + 128, t, self.obs, self.tref); e.append(np.abs(sg * T.path(h['delta'], h['va'], h['vb'])[[0, -1]] + [h['x'], h['y']] - np.array(h['ends'])).max())
            return max(e) if full else float(np.sum(np.square(e)))
        if P: half = minimize_scalar(err, bounds=(half - 3, half + .5), method='bounded', options=dict(xatol=1e-3)).x; self.miss = err(half, True)
        self.t = np.linspace(self.tref - half, self.tref + half, 61)

    def tile(self, h):
        k = h['tx'], h['ty']
        if k not in self.tiles: self.tiles[k] = geom.Tile(self.w, h['tx'] + 128, h['ty'] + 128, self.t, self.obs, self.tref)
        return self.tiles[k]

    def track(self, h, dx=0., dy=0., sigma=None):
        """Straight-line track for link.py. dx, dy: shift of the whole path in pixels."""
        T = self.tile(h); q = T.path(h['delta'], h['va'], h['vb']) + [h['x'] + dx, h['y'] + dy]
        sg = sigma or ((5., .8) if h['z'] < 7.5 else (4., .5) if h['z'] < 12 else (3., .3)); s = self.w.all_pix2world(q, 0); tb = self.t + 2457000.; ts = tb - (ephem.tess(tb) * T.n).sum(1) / link.C
        m = len(ts) // 2; f = link.frame_at(*s[m]); y = link.plane(link.unit(s[:, 0], s[:, 1]), f); g = np.linspace(ts[0], ts[-1], link.NLINE); yg = np.stack([np.interp(g, ts, y[:, i]) for i in (0, 1)], 1)
        k = np.polyfit(g - g.mean(), yg, 1); w = f[2] + k[1] @ f[:2]; w /= np.linalg.norm(w); M = self.meta
        return dict(id=f"s{M['sector']}-{M['cam']}-{M['ccd']}-{self.mode}-{h['x']:.0f}-{h['y']:.0f}", sector=M['sector'], z=round(h['z'], 2),
                    line=dict(start=ts[0], stop=ts[-1], ra=float(np.degrees(np.arctan2(w[1], w[0])) % 360), dec=float(np.degrees(np.arcsin(w[2]))), rate_ra=float(k[0][0] * link.AS), rate_dec=float(k[0][1] * link.AS), sigma_pos=sg[0], sigma_rate=sg[1]))


if __name__ == '__main__':
    F = collect(); print(len(F), 'field lists')
    for (n, m), o in sorted(F.items()):
        J = o['json']; L = Lite(J, m); g = {q: sum(h['good'] and h['z'] >= 6.5 for h in J['peaks'][q]) for q in ('fwd', 'rev')}
        print(n, m, o['src'], g, f'ends off by {L.miss:.3f} px', 'span %.2f' % (L.t[-1] - L.t[0]), 'OTHER VERSION ON ' + str(o['also']) if o['also'] else '', flush=True)
