"""Session G p2: step 1 over a wide field (for shifted-centre controls). Same S/N map and fit as p2_lib.Img, less memory."""
import numpy as np, p2_lib as L
from scipy.ndimage import gaussian_filter, maximum_filter
pix = L.pix


class Im:
    def __init__(self, layer, ccd, ra, de, half):
        a, w, hd = pix.ccd(layer, ccd); self.w = w; self.ccd = ccd; self.layer = layer; self.sig = L.Img.__new__(L.Img).__class__ and None
        import os, json
        f = L.W + 'sig_%s.json' % ccd
        if os.path.exists(f): sig, ns = json.load(open(f))
        else: sig, ns = L.star_sigma(a); json.dump([sig, ns], open(f, 'w'))
        self.sig = sig if np.isfinite(sig) else 1.7; x, y = map(float, w.all_world2pix(ra, de, 0)); xi, yi = int(round(x)), int(round(y)); self.x0, self.y0 = max(0, xi - half), max(0, yi - half)
        s = np.array(a[self.y0:max(0, yi + half + 1), self.x0:max(0, xi + half + 1)], np.float32); self.ok = min(s.shape, default=0) >= 30
        if not self.ok: return
        bad = ~np.isfinite(s) | (s == 0); med = float(np.median(s[~bad])) if (~bad).any() else 0.; s = np.where(bad, med, s); d = 1.4826 * float(np.median(abs(s[::3, ::3] - med)))
        s = s - gaussian_filter(np.clip(s, med - 5 * d, med + 5 * d), 25); g = gaussian_filter(s, self.sig); m = float(np.median(g[~bad])); self.nsm = 1.4826 * float(np.median(abs(g[~bad] - m))); self.G = ((g - m) / self.nsm).astype(np.float32)
        self.s = s.astype(np.float32); self.bad = bad; self.pixnoise = 1.4826 * float(np.median(abs(s[~bad] - np.median(s[~bad])))); self.shape = s.shape

    def at(self, ra, de, rad=.6):
        x, y = map(float, self.w.all_world2pix(ra, de, 0)); x -= self.x0; y -= self.y0; r = rad / L.PS; xi, yi = int(round(x)), int(round(y)); n = int(r) + 2
        if xi - n < 0 or yi - n < 0 or xi + n + 1 > self.shape[1] or yi + n + 1 > self.shape[0]: return None
        yy, xx = np.indices((2 * n + 1, 2 * n + 1)); m = np.hypot(xx - n - (x - xi), yy - n - (y - yi)) <= r; return float(self.G[yi - n:yi + n + 1, xi - n:xi + n + 1][m].max()), float(self.bad[yi - n:yi + n + 1, xi - n:xi + n + 1][m].mean())

    def peaks(self, thr=5.):
        pk = np.argwhere((self.G == maximum_filter(self.G, 7)) & (self.G >= thr)); ra, de = self.w.all_pix2world(pk[:, 1] + self.x0, pk[:, 0] + self.y0, 0); return pk[:, 1], pk[:, 0], self.G[pk[:, 0], pk[:, 1]], ra, de

    def fit(self, x, y):
        r = L.gfit(self.s, x, y, self.sig, self.pixnoise)
        if r is None: return None
        ra, de = self.w.all_pix2world(r['x'] + self.x0, r['y'] + self.y0, 0); r.update(ra=float(ra), dec=float(de), width_ratio=r['sig'] / self.sig); return r

    def inside(self, ra, de, margin=20):
        x, y = map(float, self.w.all_world2pix(ra, de, 0)); x -= self.x0; y -= self.y0; return margin < x < self.shape[1] - margin and margin < y < self.shape[0] - margin


class Field:
    """Image im around (a0, d0) and all other-night images there."""
    def __init__(self, im, a0, d0, half, log=print):
        self.a0, self.d0, self.cd, self.im = a0, d0, np.cos(np.radians(d0)), im; Ls = L.lst(a0, d0); me = [(i, v) for i, v in Ls.items() if L.same(i, im)]; self.me = me[0]; self.I = Im(me[0][1][0], me[0][1][1], a0, d0, half); self.ot = []
        for i, v in sorted(Ls.items()):
            if L.night(i) == L.night(im): continue
            try: J = Im(v[0], v[1], a0, d0, half)
            except Exception as e: log('    ', i, 'error', str(e)[:60]); continue
            if J.ok: self.ot.append((i, v[2], J))
        self.pk = self.I.peaks(); self.E = (self.pk[3] - a0) * self.cd * 3600; self.N = (self.pk[4] - d0) * 3600; self._c = {}

    def check(self, j):
        """Step-1 facts of peak j (cached)."""
        if j not in self._c:
            x, y, sn, ra, de = (q[j] for q in self.pk); o = [J.at(ra, de) for i, b, J in self.ot]; o = [z[0] for z in o if z is not None and z[1] == 0]; r = self.I.fit(x, y); nb = self.I.bad[max(0, y - 2):y + 3, max(0, x - 2):x + 3].any()
            self._c[j] = dict(E=float(self.E[j]), N=float(self.N[j]), sn=float(sn), ra=float(ra), dec=float(de), other_max=float(max(o, default=np.nan)), other_n=len(o), fit=r, x=int(x), y=int(y), ok=bool(len(o) >= 2 and max(o) < 3.5 and r is not None and .7 < r['width_ratio'] < 1.3 and not nb))
        return self._c[j]

    def cands(self, C, off=(0., 0.), lim=5.99, every=False):
        iv = np.linalg.inv(C); v = np.stack([self.E - off[0], self.N - off[1]], -1); q = np.einsum('ni,ij,nj->n', v, iv, v); out = []
        for j in np.where(q < lim)[0]:
            c = dict(self.check(int(j)), chi2=float(q[j]), dE=float(v[j, 0]), dN=float(v[j, 1]))
            if c['ok'] or every: out.append(c)
        return out

    def covered(self, C, off, lim):
        """Is the whole region of the shifted ellipse on the CCD cutout?"""
        w, V = np.linalg.eigh(C * lim); t = np.linspace(0, 2 * np.pi, 16, endpoint=False); P = (V * np.sqrt(w)) @ np.array([np.cos(t), np.sin(t)]); return all(self.I.inside(self.a0 + (off[0] + e) / 3600 / self.cd, self.d0 + (off[1] + n) / 3600) for e, n in P.T)
