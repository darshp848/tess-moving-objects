"""Column order and required fields for a PSV submission: official samples and the submission schema. Read-only."""
import json, re, sys, urllib.request
sys.stdout.reconfigure(encoding='utf-8'); H = {'User-Agent': 'python-urllib'}
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=20).read().decode('utf-8', 'replace')
R = 'https://raw.githubusercontent.com/IAU-ADES/ADES-Master/master/'
T = json.loads(get('https://api.github.com/repos/IAU-ADES/ADES-Master/git/trees/master?recursive=1'))['tree']; p = [x['path'] for x in T if x['path'].endswith('.psv')]; print(len(p), 'psv samples:', p[:12])
n = 0
for q in p:
    if n == 3: break
    try: t = get(R + urllib.request.quote(q))
    except Exception as e: print(q, repr(e)); continue
    h = [l for l in t.split('\n') if re.match(r'\s*(permID|provID|trkSub)', l)]; print('--', q, '| blocks:', t.count('# version'), t.count('# observatory')); print('  ', (h or ['no header'])[0][:200]); n += 1
x = get(R + 'xsd/submit.xsd'); one = lambda s: re.sub(r'\s+', ' ', s)
for pat in (r'(?s)<xsd:complexType name="OpticalType">.*?</xsd:complexType>', r'(?s)<xsd:group name="OpticalID">.*?</xsd:group>', r'(?s)<xsd:group name="Photometry">.*?</xsd:group>'):
    m = re.search(pat, x); print('\n', pat[5:60], one(m[0])[:1900] if m else 'not found')
print([one(m[0])[:300] for m in re.finditer(r'(?s)<xsd:element ref="(mag|band|notes|obsSubID)"[^>]*>', x)][:8]); d = [q['path'] for q in T if re.search(r'(?i)ades_desc.*\.(pdf|txt|md|tex)$|README', q['path'])]; print(d[:6])
