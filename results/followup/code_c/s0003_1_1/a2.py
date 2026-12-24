import sys; from pk import *; P=np.load(W+f'cloud_{PKN}.npy'); O=json.load(open(W+f'cov1_{PKN}.json'))
print('\n'.join(' %s %s %.0f s  mid %.5f  %.5f %.5f  cov %.0f %.0f %.0f  share %.2f  chips %s'%(o['image'],o['band'],o['exp'],o['mjd'],q[0],q[1],q[2][0,0],q[2][0,1],q[2][1,1],o['share'],','.join(z['chip'] for z in o['chips'])) for o,q in zip(O,pred(P,[o['mjd'] for o in O]))))
