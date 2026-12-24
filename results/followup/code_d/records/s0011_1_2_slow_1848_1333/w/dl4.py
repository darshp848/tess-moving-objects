from getdec import *
J=[('c4d_190216_083251_ooi_g_v1',k) for k in (28,21,35)]+[('c4d_190908_001759_ooi_i_v1',k) for k in ()]
def one(a):
    r,k=a
    for t in 'idw':
        fn=O+f'{r[:17]}_{t}_{k}.fits'
        if not os.path.exists(fn):
            q,b=cut(r.replace('_ooi_',f'_oo{t}_'),k,230.4,-40.5,.004); open(fn,'wb').write(b)
    print(r,k,'ok',flush=True)
with ThreadPoolExecutor(3) as p: list(p.map(one,J))
