"""render.py: put the tables and numbers into m_pairE.md."""
import subprocess, sys, json, os, time
D = '/home/user/pairE_data/'; o = subprocess.run([sys.executable, D + 'code/mkmd.py'], capture_output=True, text=True).stdout; nar = o.split('NARROW\n')[1].split('WIDE\n')[0].strip(); wid = o.split('WIDE\n')[1].split('BROAD')[0].strip()
sub = json.load(open(D + 'md/sub.json')); R = json.load(open(D + 'regions13.json')); L = ['| exposure | regions | 5-sigma limits by width | region hidden | passing | shifted regions passing | planted broad sources found |', '|---|---|---|---|---|---|---|']
for t, nm in (('res7_', 'wide'), ('res4_', 'narrow, shares too high')):
    for k in R:
        f = D + f'{t}{k}.json'
        if not os.path.exists(f): continue
        v = json.load(open(f)); inj = v['injected']; L.append('| %s %s | %s | %s | %.0f%% | %d | %d of %d | %s |' % (k, R[k]['filt'], nm, ', '.join('%s": %.1f' % (('%.1f' % float(a)), b) for a, b in v['limits'].items()), 100 * v['masked'], sum(not q['why'] for q in v['inside']), *v['shifted'], '; '.join((a if t == 'res7_' else '4" ' + R[k]['filt'] + ' ' + a).replace('FWHM 4', '4"').replace('FWHM 10', '10"') + ': ' + b for a, b in inj.items())))
s = open(D + 'md/head.md').read() + open(D + 'md/tail.md').read(); sub.update(TIME=time.strftime('%H:%M', time.gmtime()), NARROW=nar, WIDE=wid, BROAD='\n'.join(L))
for a, b in sub.items(): s = s.replace('@' + a + '@', b)
open('/home/user/tess-moving-objects/results/followup/m_pairE.md', 'w').write(s); print(s.count('@'), len(s)); print('\n'.join(L))
