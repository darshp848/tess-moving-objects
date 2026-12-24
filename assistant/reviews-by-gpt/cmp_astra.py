"""Astra's second measurement against ours, position by position. Takes Astra's chat texts from this session's own log, saves them, compares. Sends nothing.
Limits (set before, in the plan): places within 0.1 arcsec per axis or 2 sigma of both errors together; same UTC middle within 1 s."""
import datetime as dt, glob, json, math, os, re, sys
sys.stdout.reconfigure(encoding='utf-8'); S = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(S, 'astra_mpc'); os.makedirs(O, exist_ok=True); LOG = sys.argv[1]
KEY = {'A19-A27-A32': 'Independent position review', 'A5-A11-A24': 'A5 — Ready to report. 15 positions', 'A2-A13-A14': 'A2 — ready to report. 16 positions'}
got = {}
for line in open(LOG, encoding='utf-8'):
    if not any(k in line for k in KEY.values()) or 'tool_result' not in line: continue
    d = json.loads(line); c = d.get('message', {}).get('content')
    for b in c if isinstance(c, list) else []:
        if b.get('type') != 'tool_result': continue
        t = b['content'] if isinstance(b['content'], str) else '\n'.join(x.get('text', '') for x in b['content'] if x.get('type') == 'text')
        for k, m in KEY.items():
            if m in t and 'Source element' in t:
                u = t[t.rindex('You said:'):] if t.count('You said:') else t
                a = u.index('Worked for'); got[k] = u[a:u.index('ChatGPT can make mistakes')].strip()
for k, t in got.items(): open(os.path.join(O, f'astra_{k}.md'), 'w', encoding='utf-8', newline='\n').write(t + '\n')
print({k: len(t) for k, t in got.items()})
ROW = re.compile(r'^(A\d+) (?:(×†?|†) )?(\S+) ([A-Z0-9]{3}) (\d{4}-\d\d-\d\d)[T ](\d\d:\d\d:\d\d\.\d+)Z? ([\d.]+) ([+-][\d.]+) ([\d.]+)(?:/|, )([\d.]+) ([\d.]+) ')
P = lambda s: dt.datetime.fromisoformat(s.replace('Z', '')); A = {}
for t in got.values():
    for l in t.split('\n'):
        m = ROW.match(l)
        if m: A.setdefault(m[1], []).append(dict(x=bool(m[2]), im=m[3], stn=m[4], t=P(m[5] + 'T' + m[6]), ra=float(m[7]), de=float(m[8]), se=float(m[9]), sn_=float(m[10]), sn=float(m[11])))
out = {}
for o in ('A2', 'A5', 'A11', 'A13', 'A14', 'A19', 'A24', 'A27', 'A32'):
    J = json.load(open(os.path.join(S, 'mpc_json', o + '.json'), encoding='utf-8')); W = J['positions']; ex = J.get('excluded', []); used = set(); both = []; only = []; rej = []; worst = 0; far = []
    for p in W:
        T = P(p['utc_mid']); c = [(abs((a['t'] - T).total_seconds()), i) for i, a in enumerate(A[o])]; d, i = min(c)
        if d > 5: only.append(p['image'][:34] + f" S/N {p['sn']}"); continue
        a = A[o][i]; used.add(i); e = (a['ra'] - p['ra_deg']) * 3600 * math.cos(math.radians(p['dec_deg'])); n = (a['de'] - p['dec_deg']) * 3600; s = max(abs(e) / math.hypot(a['se'], p['rms_ra']), abs(n) / math.hypot(a['sn_'], p['rms_dec']))
        if a['x']: rej.append(p['image'][:34] + f' d {e:+.3f} {n:+.3f}'); continue
        ok = (abs(e) <= .1 and abs(n) <= .1) or s <= 2; both.append((p['utc_mid'], round(e, 3), round(n, 3), round(s, 1), round(d, 3), p['stn'], a['stn'])); worst = max(worst, abs(e), abs(n))
        if not ok or max(abs(e), abs(n)) > .1: far.append((p['image'][:30], round(e, 3), round(n, 3), round(s, 1), 'OK' if ok else 'FAILS'))
    extra = [f"{a['im'][:28]} {a['t']:%Y-%m-%d} S/N {a['sn']}" for i, a in enumerate(A[o]) if i not in used and not a['x']]
    me = sum(b[1] for b in both) / len(both); mn = sum(b[2] for b in both) / len(both); out[o] = [b[0] for b in both]
    print(f"\n{o}: ours {len(W)}, Astra {sum(not a['x'] for a in A[o])}, BOTH {len(both)} on {len({b[0][:10] for b in both})} dates | mean shift {me:+.3f} {mn:+.3f}, largest {worst:.3f} arcsec, largest time gap {max(b[4] for b in both):.3f} s, station codes {sorted({(b[5], b[6]) for b in both})}")
    if far: print('   over 0.1:', far)
    if only: print('   only ours:', only)
    if rej: print('   Astra measured but withheld:', rej)
    if extra: print('   only Astra:', extra)
json.dump(out, open(os.path.join(O, 'both.json'), 'w'), indent=0); print('\npositions accepted by both:', sum(map(len, out.values())))
