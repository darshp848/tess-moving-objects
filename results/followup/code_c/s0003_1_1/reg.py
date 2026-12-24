"""reg.py CLOUD COVFILE [images] : regions as text for the rule file"""
import sys; from pk import *
C=np.load(W+sys.argv[1]); O=[o for o in json.load(open(W+sys.argv[2])) if len(sys.argv)<4 or o['image'] in sys.argv[3:]]
for o,q in zip(O,pred(C,[o['mjd'] for o in O])): print(' %s %s %.0f s mid %.5f  %.6f %.6f  cov %.3f %.3f %.3f  chips %s'%(o['image'],o['band'],o['exp'],o['mjd'],q[0],q[1],q[2][0,0],q[2][0,1],q[2][1,1],','.join(z['chip'] for z in o['chips'])))
