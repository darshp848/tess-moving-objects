"""Fetch the Minor Planet Center's public rule pages as text and print the parts on archive images, codes and credit."""
import html, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding='utf-8')
P = {'reporting': 'https://docs.minorplanetcenter.net/mpc-ops-docs/astrometry/reporting-observations/',
     'program': 'https://docs.minorplanetcenter.net/mpc-ops-docs/observatory-and-program-codes/program-codes/',
     'jan2025': 'https://buttondown.com/MPC_newsletter/archive/newsletter-january-2025/',
     'oct2025': 'https://buttondown.com/MPC_newsletter/archive/newsletter-october-2025/',
     'values': 'https://docs.minorplanetcenter.net/mpc-ops-docs/observations/valid-ades-values/',
     'astrometry': 'https://www.minorplanetcenter.net/iau/info/Astrometry.html'}


def get(u):
    try:
        t = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'python-urllib'}), timeout=40).read().decode('utf-8', 'replace')
        L = sorted(set(re.findall(r'href="([^"]*(?:sarc|SARC|program|archiv)[^"]*)"', t)))
        t = re.sub(r'(?is)<(script|style|nav|header|footer).*?</\1>', ' ', t); t = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'(?i)</(p|li|h\d|tr|div)>|<br[^>]*>', '\n', t)))
        return [re.sub(r'\s+', ' ', x).strip() for x in t.split('\n') if x.strip()], L
    except Exception as e: return [f'FAILED {type(e).__name__} {e}'], []


with ThreadPoolExecutor(6) as ex: R = dict(zip(P, ex.map(get, P.values())))
W = re.compile(r'archiv|SARC|program code|remeasur|re-measur|discover|credit|TNO|trans-Nept|one tracklet|at least two|isolated|original team|link', re.I)
for k, (L, links) in R.items():
    print(f'\n##### {k}: {len(L)} lines; links {links[:12]}')
    n = 0
    for x in L:
        if W.search(x) or x.startswith('FAILED'): print(' -', x[:620]); n += 1
        if n > 26: break
