import sys; from pk import *   # cw.py CLOUD OUT nq date0 date1 [date0 date1 ...]
C=np.load(W+sys.argv[1]); nq=int(sys.argv[3]); O=[]
for a,b in zip(sys.argv[4::2],sys.argv[5::2]): O+=cover(C,mj(a),mj(b),1.5,nq,near=.7)
json.dump(O,open(W+sys.argv[2],'w'))
if O:
    for o,q in zip(O,pred(C,[o['mjd'] for o in O])): w=np.linalg.eigvalsh(q[2])**.5; print(PKN,o['image'],o['band'],o['exp'],'%.5f'%o['mjd'],o['chips'][0]['layer'],[z['chip'] for z in o['chips']],'share %.2f'%o['share'],'%.4f %.4f sd %.1f x %.1f'%(*q[:2],w[1],w[0]),flush=True)
