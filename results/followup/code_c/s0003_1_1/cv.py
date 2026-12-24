import sys; from pk import *
C=np.load(W+sys.argv[1]); 
for a,b,nq in (('2018-06-20','2018-08-31',3),('2017-07-10','2018-01-31',11),('2019-07-10','2020-01-31',11)):
    if len(sys.argv)>2 and a[:4] not in sys.argv[2:]: continue
    O=cover(C,mj(a),mj(b),2. ,nq,near=.6); json.dump(O,open(W+f'cv_{PKN}_{a[:4]}.json','w')); 
    if not O: continue
    for o,q in zip(O,pred(C,[o['mjd'] for o in O])): w=np.linalg.eigvalsh(q[2])**.5; print(PKN,o['image'],o['band'],o['exp'],'%.5f'%o['mjd'],o['chips'][0]['layer'],[z['chip'] for z in o['chips']],'share %.2f'%o['share'],'%.4f %.4f sd %.1f x %.1f'%(*q[:2],w[1],w[0]),flush=True)
