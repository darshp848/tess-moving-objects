"""Does NOIRLab's public Data Lab list the 1 June 2025 DECam image at signal 3's predicted place, and under which cutout address?
Lists only; no image is fetched. The 2024 image is the control."""
import re, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding='utf-8')
Q = [(n, svc, ra, de, key) for svc in ('calibrated_all', 'nsa', 'ls_dr10') for n, ra, de, key in (('control 2024', 203.93344, 20.77097, '240401_041621'), ('2025', 204.161369, 20.273472, '250601_032153'))]
def one(q):
    n, svc, ra, de, key = q; u = f'https://datalab.noirlab.edu/sia/{svc}?' + urllib.parse.urlencode({'POS': f'{ra},{de}', 'SIZE': '0.01', 'VERB': 2})
    try: t = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'python-urllib'}), timeout=40).read().decode('utf-8', 'replace')
    except Exception as e: return f'{svc} {n}: {type(e).__name__} {e}'
    rows = re.findall(r'(?s)<TR>.*?</TR>', t); r = [x for x in rows if key in x]; url = [re.sub('&amp;', '&', m) for x in r for m in re.findall(r'https?://[^<\]]+', x)]
    d = sorted({m for x in rows for m in re.findall(r'c4d_(\d{6})_', x)}); return f'{svc} {n}: {len(rows)} rows, {len(r)} of this image; nights {d[:3]} to {d[-3:]}\n    ' + '\n    '.join(url[:4])
with ThreadPoolExecutor(3) as ex: print(*ex.map(one, Q), sep='\n')
