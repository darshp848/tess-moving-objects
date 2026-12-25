"""Leave-one-night-out with layup: python leave_layup.py FILE.psv SPLITS_OUTPUT.json OUT.json [NIGHT_NUMBER GUESS]. Without a number: every night in its own process, 3 at a time, 45 s each;
layup's own search for a first orbit is tried first and, if it does not end in time, the start is the splits.py orbit made wrong by about 1 percent. Fits the other nights and compares the left-out places with the prediction (places only; the error of the prediction is in the splits.py test)."""
import sys, os, subprocess, concurrent.futures, json, argparse, math, tempfile, numpy as np, run_layup as L
from layup.orbitfit import orbitfit
from layup.predict import predict
from layup.utilities.file_io import CSVDataReader
f, sp, out = sys.argv[1:4]; ONE = int(sys.argv[4]) if len(sys.argv) > 4 else None; GUESS = len(sys.argv) > 5; P = L.read(f); st = json.load(open(sp)); from layup.utilities.data_processing_utilities import layup_furnish_spiceypy; layup_furnish_spiceypy(L.C); R = []
J = lambda p: L.spice.str2et(p['obsTime'].rstrip('Z')) / 86400 + 2451545.0
def nights():                                                # same telescope, gaps under half a day, as in splits.py
    last = {}; g = []
    for p in P:
        q = last.get(p['stn'])
        if q and J(p) - q[1] < .5: k = q[0]
        else: k = len(g); g.append([])
        g[k].append(p); last[p['stn']] = (k, J(p))
    return g
def full_template(kw):                                       # a result row of the fit to all positions, only for its layout; all numbers are replaced
    t = tempfile.mktemp(suffix='.psv'); open(t, 'w').write('provID|stn|obsTime|ra|dec|rmsRA|rmsDec|astCat\n' + ''.join('|'.join([p['trkSub'], p['stn'], p['obsTime'], p['ra'], p['dec'].lstrip('+'), p['rmsRA'], p['rmsDec'], 'Gaia3']) + '\n' for p in P)); return orbitfit(CSVDataReader(t, 'psv', primary_id_column_name='provID').read_rows(), None, **kw).copy()
def fit(Q):
    os.environ['OMP_NUM_THREADS'] = '1'
    t = tempfile.mktemp(suffix='.psv'); open(t, 'w').write('provID|stn|obsTime|ra|dec|rmsRA|rmsDec|astCat\n' + ''.join('|'.join([p['trkSub'], p['stn'], p['obsTime'], f"{float(p['ra']):.7f}", f"{float(p['dec']):.7f}", p['rmsRA'], p['rmsDec'], 'Gaia3']) + '\n' for p in Q)); d = CSVDataReader(t, 'psv', primary_id_column_name='provID').read_rows()
    kw = dict(num_workers=1, primary_id_column_name='provID', weight_data='supplied', engine=os.environ.get('ENGINE', 'cartesian')); r = orbitfit(d, None, **kw) if not GUESS else None; how = os.environ.get('ENGINE', 'cartesian') + ', no start given'
    if GUESS or int(r['flag'][0]):                                    # started from the splits.py state made wrong by about 1 percent, as in run_layup.py
        x = np.array(st['state']); g = np.random.default_rng(5); x[:3] *= 1 + g.normal(0, .01); x[3:] *= 1 + g.normal(0, .01, 3); q = r.copy() if r is not None else full_template(kw)
        for k, v in zip(('x', 'y', 'z', 'xdot', 'ydot', 'zdot'), x): q[k] = v
        q['epochMJD_TDB'] = st['epoch_jd_tdb'] - 2400000.5; q['flag'] = 0; q['FORMAT'] = 'BCART_EQ'
        for i in range(6):
            for j in range(6): q[f'cov_{i}_{j}'] = float(i == j) * 1e-6
        r = orbitfit(d, None, initial_guess=q, **kw); how = 'started from a state wrong by about 1 percent'
    c = float(r['csq'][0])
    for _ in range(12):
        if int(r['flag'][0]): break
        n = orbitfit(d, None, initial_guess=r.copy(), **kw)
        if int(n['flag'][0]): break
        r = n; o = c; c = float(r['csq'][0])
        if abs(o - c) < 1e-3: break
    return r, how
def main():
    R = []
    if ONE is None:
        def run(k):
            o = f'{out}.{k}'
            for extra in ([], ['guess']):
                try:
                    if subprocess.run([sys.executable, __file__, f, sp, o, str(k)] + extra, capture_output=True, timeout=30 if extra == [] else 60).returncode == 0: x = json.load(open(o))[0]; os.remove(o); return dict(night=k) | x
                except subprocess.TimeoutExpired: pass
            return dict(night=k, flag='did not run')
        with concurrent.futures.ThreadPoolExecutor(3) as ex: R = list(ex.map(run, range(len(nights()))))
        json.dump(R, open(out, 'w'), indent=1); [print(x) for x in R]; sys.exit()
    for g in nights()[ONE:ONE + 1]:
        r, how = fit([p for p in P if p not in g]); row = dict(left_out=g[0]['obsTime'][:10] + ' ' + g[0]['stn'], positions=len(g), flag=int(r['flag'][0]), start=how)
        if not row['flag']:
            m = []
            for p in g: q = predict(r, p['stn'], [J(p)], num_workers=1, args=argparse.Namespace(onsky_data=False))[0]; m.append([((float(p['ra']) - q['ra_deg'] + 180) % 360 - 180) * math.cos(math.radians(float(p['dec']))) * 3600, (float(p['dec']) - q['dec_deg']) * 3600])
            m = np.array(m, float); row.update(chi2_rest=round(float(r['csq'][0]), 2), miss_arcsec=round(float(np.hypot(*m.mean(0))), 4), east=round(float(m[:, 0].mean()), 4), north=round(float(m[:, 1].mean()), 4))
        R.append(row); print(row, flush=True)
    json.dump(R, open(out, 'w'), indent=1)


if __name__ == '__main__': main()        # needed: layup starts its own processes, which import this file again
