"""Check the data file with the official ADES tools, offline, next to three broken copies that must fail."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from lxml import etree
sys.stdout.reconfigure(encoding='utf-8')
S = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(S, 'ades_official', 'ADES-Master')
OUT = os.path.join(S, 'ades_run')
os.makedirs(OUT, exist_ok=True)
env = dict(os.environ, PYTHONPATH=os.path.join(A, 'Python'))
base = open(os.path.join(S, 'signal3_mpc_draft.psv'), encoding='utf-8').read()
cases = {
    'real': base,
    'broken_band': base.replace('|Pz|', '|Qq|'),
    'broken_ra': base.replace('|194.7307108|', '|494.7307108|'),
    'broken_no_time': base.replace('|2017-03-16T07:00:53.353Z|', '||'),
}


def run(item):
    name, text = item
    assert name == 'real' or text != base, name
    p, x = os.path.join(OUT, name + '.psv'), os.path.join(OUT, name + '.xml')
    if os.path.exists(x):
        os.remove(x)
    open(p, 'w', encoding='utf-8', newline='\n').write(text)
    r = subprocess.run([sys.executable, '-m', 'ades.psvtoxml', p, x], capture_output=True, text=True, env=env, cwd=OUT, timeout=50)
    if not os.path.exists(x) or os.path.getsize(x) == 0:
        return name, 'NOT CONVERTED', (r.stderr or r.stdout).strip().splitlines()[-1:]
    xsd = etree.XMLSchema(etree.parse(os.path.join(A, 'xsd', 'submit.xsd')))
    doc = etree.parse(x)
    ok = xsd.validate(doc)
    return name, 'VALID' if ok else 'NOT VALID', len(doc.findall('.//optical')), [e.message[:230] for e in list(xsd.error_log)[:4]]


with ThreadPoolExecutor(4) as pool:
    for line in pool.map(run, cases.items()):
        print(*line, sep=' | ')
