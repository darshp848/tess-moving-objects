"""One barycentric orbit through two TESS tracks of different years and the two catalog places of a short-arc object."""
import sys; from desk import *; from shortarc import *
K = Known('/home/user/kd'); c = Cat('/home/user/kd', K); peaks, _ = collect()
find = lambda f, m, x, y: next(h for h in peaks[(f, m)] if abs(h['x'] - x) < 3 and abs(h['y'] - y) < 3)


def join(name, a, b, move=(0, 0)):
    j = int(np.flatnonzero(np.array(c.name) == name)[0]); ha, hb = find(*a), find(*b)
    if move != (0, 0): hb = dict(hb, x=hb['x'] + move[0], y=hb['y'] + move[1]); hb.pop('tx', None); hb.pop('ty', None)
    t, U, O, xb, vb, xh, tref = track_data(c, a[0], ha); t2, U2, O2, *_ = track_data(c, b[0], hb)
    nhat = (xb - O[2]) / np.linalg.norm(xb - O[2]); y0 = None; out = None
    for vr in (0., .0012, -.0012):
        q1 = fit(c, j, t, U, O, np.r_[xb, vb + vr * nhat], tref)                                 # start from the one-track fit
        q = fit(c, j, np.r_[t, t2], np.r_[U, U2], np.r_[O, O2], q1.x, tref)
        if out is None or q.cost < out.cost: out = q
    return float(2 * out.cost)


if __name__ == '__main__':
    a, b = ('s0007_1_3', 'slow', 921.4, 1774.2), ('s0034_1_3', 'slow', 1602.1, 1601.4)
    print('2026 ES136, S7 + S34, chi2', round(join('2026 ES136', a, b), 2), 'for 18')
    print('control, S34 track moved 3 px', round(join('2026 ES136', a, b, (3, 0)), 1), '; moved 10 px', round(join('2026 ES136', a, b, (10, 5)), 1))
