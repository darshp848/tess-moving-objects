"""Axis ratio and angle of the fit at one place, and of the stars of the same chip. shape.py PRED.json DIR RA DEC OBS ..."""
import sys, runpy, numpy as np
ra, de = float(sys.argv[3]), float(sys.argv[4]); a = sys.argv; sys.argv = ['x', a[1], a[2], '/dev/null', '22'] + a[5:]; src = open('cfht_look.py').read().split("if __name__ == '__main__':")[0]; exec(src)
for i in I:
    x, y = i['pix'](ra, de)
    if not (10 < x < i['n'][0] - 10 and 10 < y < i['n'][1] - 10): continue
    f = fit(i['d'], i['b'], i['rms'], x, y); S = i['S']; k = np.where((S['peak'] > 10 * i['rms']) & (S['peak'] < 60 * i['rms']) & (S['flag'] == 0) & (np.hypot(S['x'] - x, S['y'] - y) < 700))[0][:150]; q = [fit(i['d'], i['b'], i['rms'], S['x'][j], S['y'][j]) for j in k]; q = [v for v in q if v and v['sn'] > 8]; r = np.array([v['ratio'] for v in q]); s = np.array([v['sig'] for v in q]) / i['s0']; print(i['obs'], i['ccd'], 'source ratio %.2f width %.2f S/N %.1f' % (f['ratio'], f['sig'] / i['s0'], f['sn']) if f else 'none', 'stars like it: ratio 5 50 95%%: %s width %s n %d' % (np.percentile(r, [5, 50, 95]).round(2), np.percentile(s, [5, 50, 95]).round(2), len(r)), flush=True)
    j, l = int(round(y)), int(round(x)); np.save(f"{os.environ['OPEN_WORK']}/c54/st_{i['obs']}.npy", i['d'][j - 30:j + 31, l - 30:l + 31])
