"""Every text file of the public SkyDex repository: rows with a place (decimal degrees or hours) and a date on the same line, against A11's place at that date.  skydex_scan.py REPO ORBIT.json OUT.json
Kept: 30 arcsec + 5 S, plus 5 arcsec for places from the centre of the Earth (motion within the two-day grid is straight). Rows of a place on A11's path at any time since 1995 but without a date are counted per file. Our own entries are set aside.
Control: a false row on A11's place is added to the text and must be found."""
import sys, re, json, subprocess, os, numpy as np, core, screen_pos as sp
repo, orb, outf = sys.argv[1:]; os.environ['GIT_NO_LAZY_FETCH'] = '1'; X, t0, U, S = sp.prep(json.load(open(orb))['A11'])
ls = [l.split(None, 4) for l in subprocess.run(['git', '-C', repo, 'ls-tree', '-r', 'HEAD'], capture_output=True, text=True).stdout.splitlines()]; F = [(l[2], l[3]) for l in ls if re.search(r'\.(csv|json|jsonl|md|mdx|psv|tsv|txt|dat|ecsv|yaml|yml|py|ts)$', l[3], re.I)]
OWN = re.compile(r'tess-archive-distant-object-candidates|tmo0003-tess-decam-tno-candidate|TMOA', re.I); num = re.compile(r'(?<![\w.])[-+]?\d+\.\d+(?:[eE][-+]?\d+)?'); iso = re.compile(r'((?:19|20)\d\d)-(\d\d)-(\d\d)(?:[T ](\d\d):(\d\d)(?::(\d\d(?:\.\d+)?))?)?'); sx = re.compile(r'(?<!\d)(\d\d)[ :h](\d\d)[ :m](\d\d(?:\.\d+)?)s?["|,;\s]*([-+]?)(\d\d)[ :d](\d\d)[ :m\'](\d\d(?:\.\d+)?)')
yr = 2000 + (sp.DAYS - 2451545) / 365.25; m = yr > 1995; fine = np.concatenate([U[m][:-1] * (1 - g) + U[m][1:] * g for g in np.arange(0, 1, .25)]); fine /= np.linalg.norm(fine, axis=1)[:, None]
from scipy.spatial import cKDTree
T = cKDTree(fine); ra_ = np.degrees(np.arctan2(fine[:, 1], fine[:, 0])) % 360; de_ = np.degrees(np.arcsin(fine[:, 2])); dlo, dhi = de_.min() - .1, de_.max() + .1; rel = (ra_ + 180) % 360 - 180; rlo, rhi = rel.min() - .1, rel.max() + .1; print('box RA', rlo, rhi, 'Dec', dlo, dhi)
def place(jd): x = (jd - sp.T0) / 2; k = int(x); f = x - k; v = U[k] * (1 - f) + U[k + 1] * f; return v / np.linalg.norm(v), max(S[k], S[k + 1])
def scan(path, txt, res):
    for ln in txt.split('\n') if len(txt) < 4e8 else []:
        if len(ln) > 20000: seg = re.split(r'(?<=[}\]])', ln)
        else: seg = [ln]
        for s in seg:
            v = [float(x) for x in num.findall(s)]
            if len(v) < 2 and not sx.search(s): continue
            pr = set()
            for i, a in enumerate(v):
                if 0 <= a < 360 and rlo < (a + 180) % 360 - 180 < rhi:
                    for d in v[i + 1:i + 4]:
                        if dlo < d < dhi: pr.add((a, d))
            for g in sx.findall(s):
                a = 15 * (float(g[0]) + float(g[1]) / 60 + float(g[2]) / 3600); d = (float(g[4]) + float(g[5]) / 60 + float(g[6]) / 3600) * (-1 if g[3] == '-' else 1)
                if rlo < (a + 180) % 360 - 180 < rhi and dlo < d < dhi: pr.add((a, d))
            if not pr: continue
            res['rows_in_box'] += 1; J = [x for x in v if 2449718 < x < 2462000] + [x + 2400000.5 for x in v if 49718 < x < 62000]
            for q in iso.findall(s):
                try: J.append(float((np.datetime64('-'.join(q[:3])) - np.datetime64('1970-01-01')).astype(int)) + 2440587.5 + ((int(q[3]) + int(q[4]) / 60 + float(q[5] or 0) / 3600) / 24 if q[3] else .5))
                except ValueError: pass
            res['dated'] += bool(J)
            for a, d in pr:
                w = core.unit(a, d)
                if J:
                    for j in [z for z in J if 2449718 < z < 2462000]:
                        p, sg = place(j); c = np.linalg.norm(w - p) * core.AS; res['near'].append((round(float(c), 1), path, a, d, j))
                        if c < 35 + 5 * sg * 3600: res['kept'].append((path, a, d, j, round(float(c), 1), s[:200]))
                elif T.query(w)[0] * core.AS < 35: res['undated'][path] = res['undated'].get(path, 0) + 1
    res['near'] = sorted(res['near'])[:8]
new = lambda: dict(rows_in_box=0, dated=0, near=[], kept=[], undated={}); r = new(); p, _ = place(2457000.5); a, d = np.degrees(np.arctan2(p[1], p[0])) % 360, np.degrees(np.arcsin(p[2])); c = new(); scan('control', f'x,2014-12-09T00:00:00,{a:.5f},{d:.5f}\ny,57000.0,{a:.5f},{d:.5f}\nz,{a:.5f},{d:.5f}', c); print('control', len(c['kept']), 'dated of 2,', c['undated'])
own = new(); miss = []; pr = subprocess.Popen(['git', '-C', repo, 'cat-file', '--batch'], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
for n, (h, path) in enumerate(F):
    pr.stdin.write((h + '\n').encode()); pr.stdin.flush(); q = pr.stdout.readline().split()
    if q[1] == b'missing': miss.append(path); continue
    b = pr.stdout.read(int(q[2])); pr.stdout.read(1); scan(path, b.decode('utf8', 'replace'), own if OWN.search(path) else r)
    if n % 2000 == 0: print(n, len(F), r['rows_in_box'], len(r['kept']), flush=True)
print('files', len(F), 'not read (over 2 MB)', len(miss), miss[:5], '\nrows in box', r['rows_in_box'], 'dated', r['dated'], 'kept', len(r['kept'])); [print(k) for k in r['kept'][:20]]; print('nearest', r['near'][:5]); print('undated on path', sum(r['undated'].values()), sorted(r['undated'].items(), key=lambda x: -x[1])[:10]); print('own rows kept', len(own['kept']))
json.dump(dict(files=len(F), not_read=miss, others={**r, 'undated': len(r['undated']), 'undated_rows': sum(r['undated'].values())}, own_rows_kept=len(own['kept']), control=len(c['kept'])), open(outf, 'w'), indent=1)
