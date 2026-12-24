"""The Minor Planet Center's three pages on archive images, in full, as text."""
import html, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding='utf-8'); B = 'https://docs.minorplanetcenter.net/mpc-ops-docs/archival-submissions/'
P = ['', 'how-to-submit-archival-observations/', 'how-archival-observations-are-validated/', 'sarc/']


def get(p):
    try: t = urllib.request.urlopen(urllib.request.Request(B + p, headers={'User-Agent': 'python-urllib'}), timeout=40).read().decode('utf-8', 'replace')
    except Exception as e: return [f'FAILED {type(e).__name__} {e}']
    m = re.search(r'(?is)<article.*?</article>', t); t = m[0] if m else t
    t = re.sub(r'(?is)<(script|style|nav).*?</\1>', ' ', t); t = re.sub(r'(?i)</t[dh]>', ' | ', t)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'(?i)</(p|li|h\d|tr|div)>|<br[^>]*>', '\n', t))); return [re.sub(r'\s+', ' ', x).strip() for x in t.split('\n') if x.strip(' |\n')]


with ThreadPoolExecutor(4) as ex:
    for p, L in zip(P, ex.map(get, P)): print(f'\n##### {p or "index"}'); print('\n'.join(x[:700] for x in L)[:7500])
