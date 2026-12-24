"""Fit a position file (.psv, ADES form) with layup, as a check on our own orbit.

    LAYUP_PYTHON=/path/to/env/bin/python python outside_check.py positions.psv        (or --test)

Set up once:  uv venv -p 3.12 lay && uv pip install -p lay layup && lay/bin/layup bootstrap   (800 MB of public files)
layup: M. Holman and others, github.com/Smithsonian/layup, version 1.1.0, MIT License. It is installed, not copied.
Two things to know: (1) without weight_data='supplied' layup gives every position an error of 1 arcsec;
(2) it could not start on about one sparse arc in five; give it a rough orbit then (--guess state.json with x, ep: barycentric ICRF, au, au/day, JD TDB).
Prints the barycentric state, the errors of its parts and chi-square. A difference of more than 0.1 sigma from ours needs a reason.
"""
import json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))


def fit(psv, guess=None, engine='cartesian'):
    head, rows = None, []
    for l in open(psv):
        l = l.rstrip('\n')
        if l.startswith(('#', '!')) or not l.strip(): continue
        f = [q.strip() for q in l.split('|')]
        if 'obsTime' in f: head = f; continue
        rows.append(dict(zip(head, f)))
    if not rows: raise SystemExit('no positions in ' + psv)
    with tempfile.TemporaryDirectory() as d:
        with open(d + '/in.psv', 'w') as h:
            h.write('provID|stn|obsTime|ra|dec|rmsRA|rmsDec|astCat\n')
            for r in rows: h.write('|'.join(['OBJ', r['stn'], r['obsTime'], r['ra'], r['dec'].lstrip('+'), r['rmsRA'], r['rmsDec'], r.get('astCat') or 'Gaia3']) + '\n')
        a = [os.environ['LAYUP_PYTHON'], HERE + '/lay_run.py', d + '/in.psv', d + '/out.json', engine]
        if guess: json.dump({'OBJ': guess}, open(d + '/g.json', 'w')); a.append(d + '/g.json')
        q = subprocess.run(a, capture_output=True, text=True, timeout=600)
        if q.returncode: raise RuntimeError(q.stderr[-800:])
        r = json.load(open(d + '/out.json'))['OBJ']
    r['n'] = len(rows); return r


if __name__ == '__main__':
    if '--test' in sys.argv:
        r = fit(os.path.join(HERE, '../../assistant/report/signal3_positions.psv')); print(r['chi2'], r['flag']); assert r['flag'] == 0 and abs(r['chi2'] - 12.835) < .05; print('test passed')
    else:
        g = json.load(open(sys.argv[sys.argv.index('--guess') + 1])) if '--guess' in sys.argv else None; r = fit(sys.argv[1], g)
        print('flag', r['flag'], '(0 is good)  positions', r['n'], ' chi2 %.2f' % r['chi2']); print('epoch JD TDB', r['ep']); print('state', r['x']); print('errors', [max(r['C'][i * 7], 0) ** .5 for i in range(6)])
