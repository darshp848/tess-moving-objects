"""Read the MPC / ADES pages Astra cites and print the passages that decide each point. Read-only, no personal details."""
import html, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding='utf-8')
D = 'https://docs.minorplanetcenter.net/mpc-ops-docs/'
U = {'values': D + 'observations/valid-ades-values/', 'notes': D + 'observations/observation-notes/', 'report': D + 'astrometry/reporting-observations/',
     'archival': D + 'archival-submissions/how-to-submit-archival-observations/', 'accept': D + 'identifications/acceptance-criteria/',
     'xsd': 'https://raw.githubusercontent.com/IAU-ADES/ADES-Master/master/xsd/submit.xsd', 'psv': 'https://raw.githubusercontent.com/IAU-ADES/ADES-Master/master/README.md'}
def get(k):
    try:
        t = urllib.request.urlopen(urllib.request.Request(U[k], headers={'User-Agent': 'python-urllib'}), timeout=25).read().decode('utf-8', 'replace')
        if k in ('xsd', 'psv'): return k, t
        m = re.search(r'(?is)<article.*?</article>', t); t = m[0] if m else t
        return k, re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'(?is)<(script|style|nav).*?</\1>', ' ', t))))
    except Exception as e: return k, 'FAILED ' + repr(e)
P = dict(ThreadPoolExecutor(4).map(get, U))
def show(k, pat, w=260, n=4):
    t = P[k]; print(f'\n## {k} /{pat}/  ({len(t)} chars)'); last = -1; c = 0
    if t.startswith('FAILED'): print(t); return
    for m in re.finditer(pat, t):
        if m.start() < last: continue
        a, b = max(0, m.start() - w), m.end() + w; print('...', re.sub(r'\s+', ' ', t[a:b])); last = b; c += 1
        if c == n: break
    if not c: print('no hit')
show('values', r'Gaia3E|Gaia3\b', 200, 2); show('values', r'(?i)deprecat', 260, 3); show('values', r'\bSg\b', 260, 2)
show('notes', r'\bZ\b', 320, 4); show('notes', r'W84', 200, 2)
show('report', r'(?i)single|singleton', 260, 3); show('archival', r'(?i)time[- ]sensitive', 420, 2); show('accept', r'(?i)singleton|single', 220, 3)
show('xsd', r'permID', 260, 4); show('xsd', r'maxLength value="100"', 260, 2); show('xsd', r'name="line"', 260, 1)
