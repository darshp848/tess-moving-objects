import sys; from tap import tap
a=tap(sys.argv[1],url='https://archive.eso.org/tap_obs/sync'); print(len(a) if a is not None else None)
if a: print(','.join(a[0])); [print(','.join(str(v)[:60] for v in r.values())) for r in a[:40]]
