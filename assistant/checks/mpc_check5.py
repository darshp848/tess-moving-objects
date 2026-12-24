"""Remaining format points: band table, archival page in full, observer names, context block in the schema. Read-only."""
import html, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding='utf-8')
D = 'https://docs.minorplanetcenter.net/mpc-ops-docs/'
U = {'values': D + 'observations/valid-ades-values/', 'archival': D + 'archival-submissions/how-to-submit-archival-observations/', 'details': D + 'observations/observational-details/',
     'form': 'https://minorplanetcenter.net/submit_psv', 'xsd': 'https://raw.githubusercontent.com/IAU-ADES/ADES-Master/master/xsd/submit.xsd'}
one = lambda s: re.sub(r'\s+', ' ', s)
def get(k):
    try:
        t = urllib.request.urlopen(urllib.request.Request(U[k], headers={'User-Agent': 'python-urllib'}), timeout=25).read().decode('utf-8', 'replace')
        if k == 'xsd': return k, t
        m = re.search(r'(?is)<article.*?</article>', t); t = m[0] if m else t
        return k, one(html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'(?is)<(script|style|nav).*?</\1>', ' ', t))))
    except Exception as e: return k, 'FAILED ' + repr(e)
P = dict(ThreadPoolExecutor(4).map(get, U))
v = P['values']; i = v.find('Photometric Passbands'); print('## bands', v[i:i + 2300])
print('\n## archival', P['archival'][:3300])
d = P['details']; print('\n## details', len(d), d[:200] if d.startswith('FAILED') else '')
for m in list(re.finditer(r'(?i)observers?\b[^.]{0,80}(name|initial)|initials', d))[:5]: print('...', d[max(0, m.start() - 150):m.end() + 300])
print('\n## form', P['form'][:1500])
m = re.search(r'(?s)<xsd:complexType name="ObsContextType">.*?</xsd:complexType>', P['xsd']); print('\n## obsContext', one(m[0]) if m else 'not found')
