from pk import *
P=cloud(n=1500); np.save(W+f'cloud_{PKN}.npy',P); e=els(P); print(PKN,{k:np.percentile(v,[2.5,16,50,84,97.5]).round(2).tolist() for k,v in e.items()})
O=cover(P,58345,58470,3.,5); json.dump(O,open(W+f'cov1_{PKN}.json','w'))
for o,q in zip(O,pred(P,[o['mjd'] for o in O])): print(o['image'],o['band'],o['exp'],'%.5f'%o['mjd'],[z['chip'] for z in o['chips']],o['chips'][0]['layer'],'share %.2f'%o['share'],'%.5f %.5f'%q[:2],'cov',q[2].round(1).tolist())
