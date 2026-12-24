"""Allowed star catalogues, magnitude catalogues, bands and notes in the Minor Planet Center's list."""
import html, re, sys, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
t = urllib.request.urlopen(urllib.request.Request('https://docs.minorplanetcenter.net/mpc-ops-docs/observations/valid-ades-values/', headers={'User-Agent': 'python-urllib'}), timeout=25).read().decode('utf-8', 'replace')
t = re.sub(r'(?is)<(script|style|nav).*?</\1>', ' ', t); t = re.sub(r'(?i)</t[dh]>', ' | ', t); t = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'(?i)</(p|li|h\d|tr|div)>', '\n', t)))
for x in t.split('\n'):
    x = re.sub(r'[\s|]+$', '', re.sub(r'\s+', ' ', x)).strip()
    if re.search(r'Gaia|Legacy|DECaLS|\bDES\b|DECam|non-survey|[Ss]tack|^(g|r|i|z|Sg|Sr|Si|Sz|Lg|Lr|Li|Lz|Z|K)\s*\|', x): print(x[:210])
