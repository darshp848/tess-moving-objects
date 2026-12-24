"""Add the four 2013 chips to the branch archive-files: files, manifest entries and a paragraph in its README. Appends only; never forces."""
import json, os, shutil, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8'); S = os.path.dirname(os.path.abspath(__file__)); WT = os.path.join(S, 'tess-archive')
def git(*a, ok=False):
    r = subprocess.run(['git', *a], cwd=WT, capture_output=True, text=True, encoding='utf-8')
    if r.returncode and not ok: print('git', a[0], 'failed:', r.stderr[-300:]); sys.exit(1)
    return r
git('fetch', '-q', 'origin', 'archive-files', ok=True); git('checkout', '-q', '--detach', 'origin/archive-files')
R = json.load(open(os.path.join(S, 'wanted', 'manifest_2013.json'))); assert all(r['state'] == 'ok' for r in R) and len(R) == 4
for r in R:
    for k in ('file', 'quality_file'):
        if r.get(k): shutil.copy2(os.path.join(S, 'wanted', r[k]), os.path.join(WT, 'files', r[k]))
p = os.path.join(WT, 'manifest.json'); M = json.load(open(p, encoding='utf-8')); M = [m for m in M if m.get('image') not in {r['image'] for r in R}] + R
json.dump(M, open(p, 'w', encoding='utf-8', newline='\n'), indent=1)
t = ['', '## Lead: 5 May 2013, four r exposures of 75 s (program 2013A-0327)', '',
     'Calibrated chips ("ooi", archive version v1), chip 14 (S15) in all four. Your place 260.32536, -28.10813 falls well inside the chip. x, y below come from the header alone; no pixel was looked at here.', '',
     '| Image | DATE-OBS (UTC) | HDU | x, y of your place | Quality map |', '|---|---|---|---|---|']
t += [f"| {r['image']} | {r['date_obs']} | {r['hdu']} | {r['x']}, {r['y']} | {'yes' if r.get('quality_file') else 'none in the archive'} |" for r in R]
t += ['', 'The error you gave is 42 arcsec along the track, about 160 pixels, so all of it stays on the chip. The Subaru and Isaac Newton requests stay open: both need a request in the owner\'s name.', '']
q = os.path.join(WT, 'README.md'); old = open(q, encoding='utf-8').read()
if '## Lead: 5 May 2013' not in old: open(q, 'a', encoding='utf-8', newline='\n').write('\n'.join(t))
git('add', '-A'); print(git('diff', '--cached', '--stat').stdout.strip().splitlines()[-1])
git('commit', '-q', '-m', 'Archive chips for the lead: 5 May 2013, four r exposures', '-m', 'Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>')
r = git('push', '-q', 'origin', 'HEAD:refs/heads/archive-files', ok=True); print('pushed' if r.returncode == 0 else 'PUSH FAILED ' + r.stderr[-300:], git('log', '-1', '--format=%h %s').stdout.strip())
