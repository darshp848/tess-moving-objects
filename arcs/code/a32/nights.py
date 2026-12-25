"""Exposures of the Legacy viewer at one sky place. usage: nights.py ra dec"""
import sys, re, os, json; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import prep
RX = re.compile(r'CCD (\S+) (\S+) (\d+) (\w+) , ([\d.]+) sec \(x,y ~ (-?\d+),(-?\d+)\).*?(c4d_\d{6}_\d{6}\w*).*?MJD ([\d.]+)')
def lst(ra, de, lays=('ls-dr11', 'ls-dr10')):
    L = {}
    for lay in lays:
        b = prep.get(prep.V+'exposures/', dict(ra='%.5f' % ra, dec='%.5f' % de, layer=lay))
        if isinstance(b, str): print(lay, b); continue
        s = re.sub(r'\s+', ' ', re.sub('<[^>]*>', ' ', b.decode()))
        for m in RX.finditer(s):
            g = m.groups(); L.setdefault(g[7][:17], dict(name=g[7][:17], filt=g[1], exptime=float(g[4]), x=int(g[5]), y=int(g[6]), mjd=float(g[8]), id=f'decam-{g[2]}-{g[3]}'))
    return sorted(L.values(), key=lambda e: e['mjd'])
if __name__ == '__main__':
    for e in lst(float(sys.argv[1]), float(sys.argv[2])): print(e['name'], e['filt'], '%.0f' % e['exptime'], e['id'], e['x'], e['y'])
