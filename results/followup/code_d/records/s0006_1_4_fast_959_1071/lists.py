import sys,json,time; sys.path.insert(0,'/home/user/tess-moving-objects/results/followup/code_d'); sys.argv=['x']
import zs,pickle,collections
h,S=pickle.load(open(zs.D0/'orbit.pkl','rb')); C=zs.f.Cloud(S,1000,-410,410)
what=sys.stdin.read().split()
t=time.time()
if 'ztf' in what:
    z,b=zs.f.ztf_list(C,45); json.dump(z,open('ztf.json','w')); print('ztf',len(z),b,time.time()-t,flush=True)
    for w in ((-32,-16),(-16,0),(0,16),(16,32)): print(w,collections.Counter(r['filt'] for r in z if w[0]<=r['day']<w[1]))
    for r in z: print(round(r['day'],1),r['filt'],r['exptime'],round(r['maglim'],1),r['image'][18:42])
if 'cadc' in what:
    c,b=zs.f.cadc_list(C,200); json.dump(c,open('cadc.json','w')); print('cadc',len(c),b,time.time()-t,flush=True)
    for r in c: print(r['archive'],r['instrument'],r['image'],r['filt'],round(r['day'],2),r['exptime'],r['public'],r['share'])
if 'legacy' in what:
    l,b,d=zs.f.legacy_list(C,span=100,step=5); json.dump(l,open('legacy.json','w')); print('legacy',len(l),b,d,time.time()-t,flush=True)
    for r in l: print(r['image'],r['ccd'],r['layer'],round(r['day'],2))
