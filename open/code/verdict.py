"""Reads dec/NO.json and says: pairs that fit, single sources left and what the other exposures show at their places, the share of the cloud
that all exposures together would miss, and how many of N moved clouds give a pair. verdict.py NO [N]"""
import sys, json, os, itertools, numpy as np, cloud, orbfit, linkdec
W = os.environ['OPEN_WORK']
def follow(C, J, log=print):
    """Each passing source alone with TESS: where must it be in the other exposures, and is any source there?"""
    E = J['exposures']; out = []
    for i, e in enumerate(E):
        for o in e['pass']:
            f = orbfit.fit(C, [(o['mjd'], o['ra'], o['dec'], .2, 'decam')]); r = dict(exp=e['image'][:24], day=e['day'], sn=o['sn'], mag=o['magpk'], width=o['width'], chi=round(f['chi'], 1), prob=round(f['prob'], 3), ra=round(o['ra'], 5), dec=round(o['dec'], 5), r=f['el']['r'], others=[])
            if f['prob'] > 1e-3:
                K = [k for k in range(len(E)) if k != i]; Q = json.load(open(W + '/ccds.json'))[J['no']] if K else []; T = {q['image'].split('/')[-1]: q['mjd'] + q['exptime'] / 172800 for q in Q}
                if K:
                    for k, (ra, de, s1, s2, A, D) in zip(K, orbfit.where(f, [T[E[k]['image']] for k in K], ['decam'] * len(K))):
                        from decam import inside
                        near = [(s['sn'], s['magpk'], s.get('width'), [v for _, v in s['other']], round(float(c), 1)) for s in E[k]['sources'] for c, n, _ in [inside([s['ra']], [s['dec']], A, D)] for c in [c[0]] if c < 14]
                        r['others'].append((E[k]['day'], E[k]['filt'], 'sigma %.1fx%.1f' % (s1, s2), 'rec', E[k]['recovered'].get('0.7'), 'sources', sorted(near, reverse=True)[:3]))
            out.append(r)
    return out
def moved(C, J, n=100, seed=3):
    """Pairs of nights that fit when the cloud (TESS track) is moved by 0.5 to 10 arcmin: sources of the whole chips, brought back by the same shift."""
    rng = np.random.default_rng(seed); hits = 0; tried = 0; ones = []; F = [[f for f in e.get('field', []) if f['refcover'] > .1] for e in J['exposures']]
    for _ in range(n):
        d = rng.uniform(.5, 10.) if any(F) else 1; a = rng.uniform(0, 2 * np.pi); dx, dy = d / 60 * np.cos(a), d / 60 * np.sin(a); K = dict(no=J['no'], exposures=[]); cover = 0
        for e, L in zip(J['exposures'], F):
            P = []
            for f in L:
                if not f['src']: continue
                q = np.array(f['src']); c = np.cos(np.radians(q[:, 1])); ra, de = q[:, 0] - dx / c, q[:, 1] - dy; A, D = C.places(f['mjd'], 'decam')
                from decam import inside, CHI
                chi, near, _ = inside(ra, de, A, D); P += [dict(mjd=f['mjd'], ra=float(x), dec=float(y), sn=float(s), magpk=float(m), chip=f['chip'], band=e['filt']) for x, y, s, m, k, nn in zip(ra, de, q[:, 2], q[:, 3], chi, near) if k <= CHI or nn < 1.5]
            K['exposures'].append({'pass': P})
        ones.append(np.mean([bool(e['pass']) for e in K['exposures']])); r = linkdec.run(J['no'], K, C, log=None); hits += any(x['nights'] for x in r); tried += 1
    return hits, tried, float(np.mean(ones))
if __name__ == '__main__':
    no = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 0; J = json.load(open(f'{W}/dec/{no}.json')); C = cloud.Cloud(no, n=6000, span=80); print('==', no, J['name'], 'V %.1f' % J['V'])
    for e in J['exposures']: print('  %+6.1f %s lim %.1f cloud %s planted %s sources %d pass %d %s' % (e['day'], e['filt'], e['depth5'], e['cloud'], e['recovered'], e['nsrc'], len(e['pass']), '' if e['recovered'] else e['chips']))
    for d in ('0.0', '0.7'): print('  share missed by all, dimmed by', d, round(float(np.prod([1 - e['recovered'].get(d, 0) for e in J['exposures']])), 3))
    P = linkdec.run(no, J, C); print('  pairs on different nights:', sum(p['nights'] for p in P))
    if sum(len(e['pass']) for e in J['exposures']) < 40:
        for r in follow(C, J): print('  single', r)
    if n: print('  moved clouds with a fitting pair: %d of %d; share of exposures with a passing source %.2f' % moved(C, J, n))
