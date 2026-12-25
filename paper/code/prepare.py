"""Put the inputs of the paper's scripts beside them: position files and results from this repository, two public files from the internet (32 MB)."""
import os, shutil, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(H)) + '/assistant/report/'; D = os.path.dirname(H) + '/data/'
os.makedirs(H + '/psv', exist_ok=True); os.makedirs(H + '/eph', exist_ok=True)
F = {'TMO0003': 'signal3_positions'} | {'TMOA' + n: 'mpc-final/TMOA' + n for n in '02 05 11 13 14 19 24 27 32'.split()} | {f'TMOA{n}_added': 'mpc-added/TMOA' + n for n in ('19', '24', '32')} | {'TMOA35': 'mpc-a35/TMOA35', 'TMOA36': 'mpc-a36/TMOA36'}
for a, b in F.items(): shutil.copyfile(f'{R}{b}.psv', f'{H}/psv/{a}.psv')
for f in ('orbits_fit.json', 'residuals.csv', 'loo.csv', 'derived.json', 'tess_best.json', 'tess_radec.json'): shutil.copyfile(D + f, f'{H}/{f}')
for f, u in (('de440s.bsp', 'https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp'), ('ObsCodes.html', 'https://www.minorplanetcenter.net/iau/lists/ObsCodes.html')):
    if not os.path.exists(f'{H}/eph/{f}'): print('loading', u); urllib.request.urlretrieve(u, f'{H}/eph/{f}')
print(len(F), 'position files and the saved results are in place')
