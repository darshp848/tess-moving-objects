from tie import *
W=sys.argv[1]; cat=refs(28.9634,16.7347,420,'ls-dr10',W); P=(28.9634,16.7347)
for i in list(range(1147813,1147818))+list(range(1148015,1148020)):
    for x in fits.open(f'{W}/cfht/{i}.fits')[1:]:
        t=tie(x.data.astype(float),WCS(x.header),cat); print(i,x.name,x.data.shape,t and (t['T'][:,0].round(1).tolist(),t['n'],round(t['rms'],3),round(t['sig'],2),t['npsf']))
