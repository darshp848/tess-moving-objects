import sys,collections; from pk import *
z=np.load(W+sys.argv[1]); C=z['p'][None] if sys.argv[1].endswith('npz') else np.median(z,0)[None]
if not sys.argv[1].endswith('npz'):
    e=els(z)['a']; C=z[[np.argsort(e)[len(e)//3]]]
el=dict(state(C[0])['el']); R=[]
for a,b in zip(sys.argv[2::2],sys.argv[3::2]):
    try: R+=A.exposures(el,mj(a),mj(b))
    except Exception as x: print(a,'failed',repr(x)[:100])
print(PKN,collections.Counter(r['archive'] for r in R)); json.dump(R,open(W+f'ss_{PKN}.json','w'))
for r in R:
    if r['archive'] in('decam','cfht','hsc'): print(r['archive'],r['image'][:30],'%.4f'%r['mjd'],r['filt'],r['exptime'],'%.4f %.4f'%(r['ra'],r['dec']))
