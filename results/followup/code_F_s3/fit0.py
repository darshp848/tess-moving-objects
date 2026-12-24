import sys, json, numpy as np, subprocess
sys.path.insert(0, '/home/user/wt-s3/results/followup/code_F_s3'); import orbF as O
tr = json.loads(subprocess.check_output(['git', '-C', '/home/user/wt-s3', 'show', 'origin/survey-c:results/followup/s0003_374_1776_tracks.json']))
L = [t['line'] for t in tr]
# worker C's DECam positions (rules file on survey-c, 11:51 to 12:20 UTC): mjd mid, ra, dec, sigma, site
PTS = dict(oct18=(58410.18479, 25.215138, -6.550192, .15, 'decam'), nov18r=(58452.16795, 24.264752, -6.738673, .15, 'decam'), nov18g=(58452.16932, 24.264724, -6.738670, .15, 'decam'), sep17=(58014.36641, 23.835792, -7.187553, .15, 'decam'))
def show(name, F):
    s, cov, chi2 = F.solve(); P = O.draw(s, cov, 4000); el = O.elements(P); e0 = O.elements(s)
    print(name, 'chi2 %.2f for %d numbers' % (chi2, F.nres), {k: '%.4f +- %.4f' % (e0[k][0], el[k].std()) for k in el}, flush=True); return s, cov
if __name__ == '__main__':
    out = {}
    for name, lines, pts in (('tess2', L, []), ('tess2+2018', L, ['oct18', 'nov18r', 'nov18g']), ('tess2+2018+sep17', L, ['oct18', 'nov18r', 'nov18g', 'sep17']), ('ground only', [], ['oct18', 'nov18r', 'nov18g', 'sep17'])):
        F = O.Fit(lines, [PTS[p] for p in pts])
        if not lines: F.guess = O.Fit(L[:1]).guess
        s, cov = show(name, F); out[name] = dict(s=s.tolist(), cov=cov.tolist(), chi2=F.chi2, nres=F.nres)
    json.dump(out, open(O.W / 'fits0.json', 'w'))
