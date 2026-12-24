from getdec import *
J=[('c4d_190908_001759_ooi_i_v1',60)]
def one(a):
    r,k=a
    for t in 'idw':
        fn=O+f'{r[:17]}_{t}_{k}.fits'
        if not os.path.exists(fn):
            q,b=cut(r.replace('_ooi_',f'_oo{t}_'),k,227.6,-39.88,.004); open(fn,'wb').write(b)
    print(r,k,'ok',flush=True)
with ThreadPoolExecutor(3) as p: list(p.map(one,J))
