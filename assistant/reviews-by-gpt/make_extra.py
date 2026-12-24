"""Later accepted positions for the final files. A11: our own values, checked by Astra's second job. A32: values of the first Astra session, checked by another Astra session with separate code (our own session could not download these images).
Limits as before: 0.1 arcsec per axis or 2 sigma; UTC middle within 1 s. Also saves Astra's report from this session's log and the largest difference between the two measurements."""
import datetime as dt, json, math, os, re, sys
sys.stdout.reconfigure(encoding='utf-8'); S = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(S, 'astra_mpc'); LOG = sys.argv[1]; P = lambda s: dt.datetime.fromisoformat(s.replace('Z', '').replace('T', ' ')[:23])
txt = None
for line in open(LOG, encoding='utf-8'):
    if 'ready with the new astrometry. All eight positions pass' not in line or 'tool_result' not in line: continue
    for b in json.loads(line).get('message', {}).get('content') or []:
        if not isinstance(b, dict) or b.get('type') != 'tool_result': continue
        t = b['content'] if isinstance(b['content'], str) else '\n'.join(x.get('text', '') for x in b['content'] if x.get('type') == 'text')
        if 'Source element' in t:
            u = t[t.rindex('You said:'):]; txt = u[u.index('Worked for'):u.index('ChatGPT can make mistakes')].strip()
assert txt; open(os.path.join(O, 'astra_A11-A32-extra.md'), 'w', encoding='utf-8', newline='\n').write(txt + '\n')
ROW = re.compile(r'^(A\d+) (c4d_\d{6}_\d{6})\S* W84 (\d{4}-\d\d-\d\d)[T ](\S+?)Z? ([\d.]+) ([+−-]?[\d.]+) ([\d.]+)[,/] ?([\d.]+) ([\d.]+) ', re.M); num = lambda s: float(s.replace('−', '-'))
new = {m[2]: (m[1], P(m[3] + ' ' + m[4]), num(m[5]), num(m[6]), num(m[7]), num(m[8]), num(m[9])) for m in ROW.finditer(txt)}; assert len(new) == 10, len(new)
first = {m[2]: (m[1], P(m[3] + ' ' + m[4]), m[5], m[6], m[7], m[8], m[9]) for m in ROW.finditer(open(os.path.join(O, 'astra_A19-A27-A32.md'), encoding='utf-8').read()) if m[1] == 'A32'}
draft = {}
for l in open(os.path.join(S, 'mpc_drafts', next(f for f in os.listdir(os.path.join(S, 'mpc_drafts')) if f.startswith('A11_'))), encoding='utf-8').read().split('\n'):
    if l.startswith('|TMOA11'): c = l.split('|'); draft[c[2]] = c
M = json.load(open(os.path.join(O, 'a32_meta.json'))); meta = {}
for n, r in M.items(): x = r[0]; meta[x['archive_filename'].split('/')[-1][:17]] = (int(n), P(x['dateobs_center']), x['exposure'], x['proposal'])
E, big = {'A11': [], 'A32': []}, 0
for im, (o, T, ra, de, sa, sd, sn) in sorted(new.items()):
    if o == 'A11': c = draft[im]; t1, r1, d1, a1, b1 = P(c[5]), float(c[6]), float(c[7]), float(c[8]), float(c[9])
    else:
        o1, t1, r, d, a, b, sn1 = first[im]; r1, d1, a1, b1 = float(r), float(d), float(a), float(b); n, tm, ex, pr = meta[im]; assert abs((tm - t1).total_seconds()) < .01, (im, tm, t1)
        c = ['', 'TMOA32', im, 'CCD', 'W84', t1.strftime('%Y-%m-%dT%H:%M:%S.') + f'{t1.microsecond // 1000:03d}Z', r, d, a, b, 'Gaia3', '', '', '', '', f'{ex:g}', f'{pr} expnum {n}']; assert len(c) == 17 and float(sn1) >= 5
    e, k = (ra - r1) * 3600 * math.cos(math.radians(de)), (de - d1) * 3600; dt_ = abs((T - t1).total_seconds()); ok = dt_ < 1 and (max(abs(e), abs(k)) <= .1 or max(abs(e) / math.hypot(sa, a1), abs(k) / math.hypot(sd, b1)) <= 2); big = max(big, abs(e), abs(k))
    print(im, o, f'{e:+.3f} {k:+.3f} arcsec, time {dt_:.3f} s', 'accepted' if ok else 'NOT accepted'); E[o] += [c] if ok else []
json.dump(E, open(os.path.join(O, 'extra.json'), 'w', encoding='utf-8'), indent=0); print({k: len(v) for k, v in E.items()}, 'largest difference here', round(big, 3))
w = max(float(x) for x in re.findall(r'largest ([\d.]+) arcsec', open(os.path.join(O, 'comparison.txt'), encoding='utf-8').read())); w = max(w, big); open(os.path.join(O, 'agree.txt'), 'w').write(f'{math.ceil(w * 100) / 100:.2f}'); print('all objects:', w, '->', open(os.path.join(O, 'agree.txt')).read())
