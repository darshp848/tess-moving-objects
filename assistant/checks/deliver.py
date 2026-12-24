"""Put the fetched archive chips on their own branch, archive-files, with a manifest. Run again to add files that arrive later. Never forces."""
import glob, json, os, shutil, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); S = os.getcwd().replace('\\', '/'); REPO, WT = S + '/tess-moving-objects', S + '/tess-archive'
def git(*a, d=WT, ok=False):
    r = subprocess.run(['git', *a], cwd=d, capture_output=True, text=True, encoding='utf-8')
    if r.returncode and not ok: print('git', a[0], 'failed:', r.stderr[-400:]); sys.exit(1)
    return r
git('fetch', '-q', 'origin', d=REPO); have = git('rev-parse', '-q', '--verify', 'refs/remotes/origin/archive-files', d=REPO, ok=True).returncode == 0
if not os.path.isdir(WT):
    git('worktree', 'add', '-q', '--detach', WT, 'origin/archive-files' if have else 'origin/main', d=REPO)
    if not have: git('checkout', '-q', '--orphan', 'archive-files-local'); git('rm', '-rq', '--cached', '.'); [shutil.rmtree(p) if os.path.isdir(p) else os.remove(p) for p in glob.glob(WT + '/*')]
elif have: git('checkout', '-q', '--detach', 'origin/archive-files')
os.makedirs(WT + '/files', exist_ok=True)
M = [m for m in json.load(open('wanted/manifest.json')) if m.get('file') and m.get('ccdnum')] + [json.load(open(p)) for p in sorted(glob.glob('raw_c4d_*.json'))]
if os.path.exists('wanted/manifest_calibration.json'): M += [m for m in json.load(open('wanted/manifest_calibration.json')) if m.get('right_chip')]
for m in M:
    for k in ('file', 'quality_file'):
        if m.get(k, '').endswith('.fz'): shutil.copy2('wanted/' + m[k], WT + '/files/' + m[k])
    if m.get('x') is not None and m['state'].startswith('CHECK'): m['state'] = f"predicted centre lies {max(-m['x'], m['x'] - m['size'][0], -m['y'], m['y'] - m['size'][1], 0) * .263:.0f} arcsec outside this chip; only part of the error ellipse can be on it"
json.dump(M, open(WT + '/manifest.json', 'w', encoding='utf-8'), indent=1)
T = [f"| {m.get('want', '')} | {m.get('image', m.get('what', ''))} | {str(m.get('filter', ''))[:2]} {m.get('exptime', '')} | {m['ccdnum']} {m.get('detpos', '')} | {m.get('x', '')}, {m.get('y', '')} | {m.get('state', 'calibration frame')} | `{m['file']}` |" for m in M]
open(WT + '/README.md', 'w', encoding='utf-8', newline='\n').write(open('archive_readme.md', encoding='utf-8').read().replace('@@TABLE@@', '\n'.join(T)))
git('add', '-A'); n = git('diff', '--cached', '--name-only').stdout.split()
if not n: print('nothing new'); sys.exit()
git('commit', '-q', '-m', f'Archive chips for the lead and session G: {len(n)} files', '-m', 'Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>'); r = git('push', '-q', 'origin', 'HEAD:refs/heads/archive-files', ok=True)
print('pushed' if r.returncode == 0 else 'PUSH FAILED ' + r.stderr[-300:], len(n), 'files', round(sum(os.path.getsize(p) for p in glob.glob(WT + '/files/*')) / 1e6, 1), 'MB', git('log', '-1', '--format=%h').stdout.strip())
