"""My three notes carry the time 15:20 UTC, but they were pushed at 14:55. Correct the headings on the three branches."""
import os, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8'); WT = os.getcwd() + '/tess-lead-view'
def git(*a): r = subprocess.run(['git', *a], cwd=WT, capture_output=True, text=True, encoding='utf-8'); return r.returncode, (r.stdout + r.stderr).strip()
for b, f, old in (('main', 'METHODS-PAPERS.md', '24 December 2026, 15:20 UTC'), ('lead', 'ADVICE.md', '## 15:20 UTC: your images'), ('fable-followup-2', 'WANTED-G.md', '## 15:20 UTC, from the assistant')):
    for k in range(3):
        git('fetch', '-q', 'origin'); git('checkout', '-q', '--detach', 'origin/' + b); B = open(f'{WT}/{f}', 'rb').read(); n = B.count(old.encode())
        if n != 1: print(b, f, 'found', n, 'times, left alone'); break
        open(f'{WT}/{f}', 'wb').write(B.replace(old.encode(), old.replace('15:20', '14:55').encode())); git('add', f); git('commit', '-q', '-m', f'{f}: correct the time of the last note, 14:55 UTC', '-m', 'Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>')
        c, o = git('push', '-q', 'origin', 'HEAD:refs/heads/' + b)
        if c == 0: print(b, 'corrected', git('log', '-1', '--format=%h')[1], git('show', '--stat', '--format=')[1].splitlines()[-1]); break
