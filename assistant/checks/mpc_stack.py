"""What the MPC says about positions from stacked images. Read-only, three pages side by side."""
import html, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding='utf-8'); D = 'https://docs.minorplanetcenter.net/mpc-ops-docs/'
def get(p):
    try:
        t = urllib.request.urlopen(urllib.request.Request(D + p, headers={'User-Agent': 'python-urllib'}), timeout=20).read().decode('utf-8', 'replace'); m = re.search(r'(?is)<article.*?</article>', t); t = m[0] if m else t
        return p, re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'(?is)<(script|style|nav).*?</\1>', ' ', t))))
    except Exception as e: return p, 'FAILED ' + repr(e)
for p, t in ThreadPoolExecutor(4).map(get, ('astrometry/discoveries-and-credit/', 'astrometry/reporting-observations/', 'archival-submissions/how-archival-observations-are-validated/', 'observations/observation-notes/')):
    print('##', p, len(t), t[:120] if t.startswith('FAILED') else ''); last = -1; n = 0
    for m in re.finditer(r'(?i)\bstack|co-?add', t):
        if m.start() < last or n == 4: continue
        print('  ...', t[max(0, m.start() - 280):m.end() + 420]); last = m.end() + 420; n += 1
