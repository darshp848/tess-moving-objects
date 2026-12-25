"""Places of the spacecraft for every tracklet of the isolated file that prints them (second line, code 1 = km, 2 = au; geocentre, equatorial). space_places.py KNOWNDIR -> space_places.json: key -> first and last vector in au"""
import sys, gzip, json, re; D = sys.argv[1]; out = {}
with gzip.open(D + '/mpc/itf.txt.gz', 'rt', encoding='latin1') as f:
    for l in f:
        if l[14] != 's': continue
        k = l[5:12] + l[77:80] + l[15:25]; u = 1 / 149597870.7 if l[32] == '1' else 1.
        try: v = [float(l[a:b].replace(' ', '')) * u for a, b in ((34, 45), (46, 57), (58, 69))]
        except ValueError: continue
        o = out.setdefault(k, [v, v]); o[1] = v
json.dump(out, open(D + '/space_places.json', 'w')); print(len(out))
