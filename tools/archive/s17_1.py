import json, sys, pickle, eph, hunt, places
o = json.load(open(eph.ROOT + '/results/archive/s17_orbit0.json')); T = {'c4d_180902_060017': '2018-09-02 06:00:57', 'c4d_181007_022437': '2018-10-07 02:25:35', 'c4d_181013_022856': '2018-10-13 02:30:41', 'c4d_181013_032906': '2018-10-13 03:30:02', 'c4d_181015_015027': '2018-10-15 01:52:32', 'c4d_181111_042316': '2018-11-11 04:24:26', 'c4d_180902_061924': '2018-09-02 06:20:04'}
for k in sys.argv[1:] or T:
    r = hunt.hunt(k, places.places(o, [(T[k], 'W84')])[0])
    if r: pickle.dump({a: r[a] for a in ('exp', 'trans', 'inside', 'shifted', 'pl')}, open(f'{hunt.ls1.SP}/s1_{k}.pkl', 'wb'))
