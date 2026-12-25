"""Reads the running log of decam.py for one peak, so that pairs can be looked at before the last image is in."""
import re, sys, os, ast, json
def load(no):
    J = dict(no=no, exposures=[]); E = json.load(open(os.environ['OPEN_WORK'] + '/ccds.json'))[no]
    for l in open(f"{os.environ['OPEN_WORK']}/{no}.log"):
        m = re.match(r'\S+ (\S+) (\S+) (\S+) cloud (\[.*?\]) rec (\{.*?\}) sources (\d+) pass (\[.*\]) \[\[', l)
        if not m: continue
        e = [q for q in E if m[1] in q['image']][0]; P = ast.literal_eval(m[7]); mid = e['mjd'] + e['exptime'] / 172800
        J['exposures'].append({'day': e['day'], 'filt': e['filt'], 'image': m[1], 'pass': [dict(mjd=mid, ra=p[0], dec=p[1], sn=p[2], magpk=p[3], width=p[4], chip=m[1], band=e['filt']) for p in P]})
    return J
if __name__ == '__main__':
    import linkdec
    for k in sys.argv[1:]: linkdec.run(k, load(k))
