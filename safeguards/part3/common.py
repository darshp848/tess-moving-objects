"""Shared parts of the ghost tests: sector table, frame lists, paths, mapping. Path code: search/geom.py of the linker worktree (read only)."""
import sys, os, re, json, time, threading, datetime, subprocess
import numpy as np, requests
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits
SCR = Path('/tmp/claude-0/-home-user-tess-moving-objects/e10fe077-4a75-5228-b0cb-12b4d2989204/scratchpad')
D = SCR / 'dl3'; D.mkdir(exist_ok=True); HERE = Path(__file__).resolve().parent
sys.path.append(str(SCR / 'wt' / 'linker'))
from search import geom, load
geom.ROOT = D
B = 'https://stpubdata.s3.amazonaws.com/'; UA = {'User-Agent': 'research-script/1.0'}
OBJ = {  # name: sector, ccd (camera 1), branch, file, x, y
 'A20_S1': (1, 2, 'survey-m', 'part-b/s0001_1_2', 89.7, 635.1), 'A20_S29': (29, 1, 'survey-b', 'part-b/s0029_1_1', 874.7, -.7),
 'A18_S28': (28, 1, 'survey-m', 'part-b/s0028_1_1_slow', 526.5, 1089.4), 'A18_S68': (68, 2, 'survey-m', 'part-epoch2/s0068_1_2_slow', 629.8, 922.7),
 'A8_S2': (2, 3, 'survey-b', 'part-b/s0002_1_3', 1545.5, 1356.),
 'A14_S20': (20, 2, 'survey-j', 'part-a/s0020_1_2', 737.8, 731.7), 'A14_S47': (47, 1, 'linker', 'part-p/s0047_1_1', 1366.5, 617.3),
 'A15_S20': (20, 2, 'survey-j', 'part-a/s0020_1_2_slow', 682.8, 333.8), 'A15_S60': (60, 1, 'lead', 'part-epoch2/s0060_1_1_slow', 1180.6, 1404.),
 'A15_S47': (47, 2, 'survey-j', 'part-epoch2/s0047_1_2_slow', 988.6, 845.9)}
tls = threading.local()
def get(url, tries=6, **k):
    if not hasattr(tls, 's'): tls.s = requests.Session()
    h = {**UA, **k.pop('headers', {})}
    for i in range(tries):
        try:
            r = tls.s.get(url, headers=h, timeout=(10, 90), **k); r.raise_for_status(); return r
        except Exception:
            if i == tries - 1: raise
            time.sleep(1 + 2 * i)
def ls(prefix, delim=None):
    out, tok = [], None
    while True:
        q = {'list-type': '2', 'prefix': prefix}
        if delim: q['delimiter'] = delim
        if tok: q['continuation-token'] = tok
        r = get(B, params=q).text
        out += re.findall('<CommonPrefixes><Prefix>(.*?)</Prefix>', r) if delim else re.findall('<Key>(.*?)</Key>', r)
        m = re.search('<NextContinuationToken>(.*?)</Next', r)
        if not m: return out
        tok = m[1]
def frames(sec, ccd, cam=1):
    f = D / f'keys_{sec}_{cam}_{ccd}.json'
    if f.exists(): return json.loads(f.read_text())
    days = [d for y in ls(f'tess/public/ffi/s{sec:04}/', '/') for d in ls(y, '/')]
    with ThreadPoolExecutor(8) as p: k = [x for l in p.map(lambda d: ls(f'{d}{cam}-{ccd}/'), days) for x in l]
    k = sorted(x for x in k if x.endswith('ffic.fits')); f.write_text(json.dumps(k)); return k
def ftime(k):
    y, d, H, M, S = map(int, re.search(r'tess(\d{4})(\d{3})(\d{2})(\d{2})(\d{2})-', k).groups())
    return (datetime.datetime(y, 1, 1) + datetime.timedelta(days=d - 1, hours=H, minutes=M, seconds=S)).timestamp() / 86400.
def head(key):
    """header of the image extension and the byte where its data start"""
    raw = get(B + key, headers={'Range': 'bytes=0-57599'}).content
    ends = [p for p in range(0, len(raw) - 2879, 2880) if any(raw[p + k:p + k + 8] == b'END     ' for k in range(0, 2880, 80))]
    q = ends[1] + 2880; h = fits.Header.fromstring(raw[ends[0] + 2880:q].decode('ascii', 'replace'))
    assert h['NAXIS1'] == 2136 and h['BITPIX'] == -32
    return h, q
def refhdr(sec, ccd):
    f = D / f'hdr_{sec}_1_{ccd}.json'
    if not f.exists():
        K = frames(sec, ccd)
        for j in range(len(K) // 3, len(K)):
            h, _ = head(K[j])
            if not int(h['DQUALITY']) & load.BADBITS and 'SIP' in str(h.get('CTYPE1')): break
        f.write_text(json.dumps(dict(hdr=h.tostring(sep='\n'), key=K[j])))
    return json.loads(f.read_text())['hdr']
def wcs(sec, ccd): return load.get_wcs(dict(wcs=refhdr(sec, ccd)))      # trimmed columns, 0-based
def peak(name):
    sec, ccd, b, fn, x, y = OBJ[name]
    J = json.loads(subprocess.check_output(['git', 'show', f'origin/{b}:results/{fn}.json'], cwd=HERE))
    h = min(J['peaks']['fwd'], key=lambda p: np.hypot(p['x'] - x, p['y'] - y)); assert np.hypot(h['x'] - x, h['y'] - y) < .2
    return J, h
class Path_:
    """x(t), y(t) in trimmed columns. ends_miss: largest difference to the ends saved by the search, after solving the half span."""
    def __init__(s, name):
        s.sec, s.ccd = OBJ[name][:2]; J, h = peak(name); s.h = h; s.tref = J['tref']; w = wcs(s.sec, s.ccd)
        s.obs = geom.observer(np.array([s.tref - 15.5, s.tref + 15.5])); s.w = w
        g = np.linspace(-14.5, 14.5, 581) + s.tref; T = geom.Tile(w, h['tx'] + 128, h['ty'] + 128, g, s.obs, s.tref)
        s.g = g; s.q = T.path(h['delta'], h['va'], h['vb']) + [h['x'], h['y']]
        best = min(((max(np.abs(s(s.tref - L) - h['ends'][0]).max(), np.abs(s(s.tref + L) - h['ends'][1]).max()), L) for L in np.arange(9, 14.5, .02)))
        s.ends_miss, s.half = float(best[0]), float(best[1])
    def __call__(s, t): return np.stack([np.interp(t, s.g, s.q[:, 0]), np.interp(t, s.g, s.q[:, 1])], -1)
def ridx(x):
    """readout index of a trimmed column: outputs A, C from the left, B, D from the right"""
    o = np.floor(np.asarray(x) / 512).astype(int); k = x - 512 * o
    return o, np.where(o % 2 == 0, k, 511 - k)
def mapped(x, o2, orient):
    _, j = ridx(x); j2 = j if orient == 'copied' else 511 - j
    return 512 * o2 + (j2 if o2 % 2 == 0 else 511 - j2)
