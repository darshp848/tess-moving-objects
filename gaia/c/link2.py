import pandas as pd
o=pd.read_csv('/home/user/tess-moving-objects/gaia/c/DETECTION-COUNTS.csv');o=o[(o.kind!='comet')&(o.orbit_ok_frac>.9)&(o.r_min>5.3)];o['Gp']=o.V_med-.08
for n,z in(('distant',o[(o.kind=='distant')]),('trojans',o[o.kind=='trojan'])):
    g=z.groupby(pd.cut(z.Gp,[10,19,19.5,20,20.25,20.5,20.75,21,21.5]),observed=True)
    print(n);print(g.agg(objects=('spkid','size'),crossings=('transits_expected','median'),found=('detected','median'),visits=('visits','median'),pair_visits=('visits_ge2','median'),p10=('visits_ge2',lambda s:s.quantile(.1)),ge3pairs=('visits_ge2',lambda s:(s>=3).mean())).round(2).to_string())
