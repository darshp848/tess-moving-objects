"""runr.py CLOUD COVFILE OUT [images] : the written test at the regions of the cloud"""
import sys; from pk import *
C=np.load(W+sys.argv[1]); O=[o for o in json.load(open(W+sys.argv[2])) if len(sys.argv)<5 or o['image'] in sys.argv[4:]]; F=W+sys.argv[3]; R=json.load(open(F)) if os.path.exists(F) else {}
for o,q in zip(O,pred(C,[o['mjd'] for o in O])):
    for x in o['chips']:
        k=o['image']+' '+x['chip']
        if k in R: continue
        try: R[k]=test(x,*q)
        except Exception as e: print('FAILED',k,repr(e)[:200],flush=True); continue
        json.dump(R,open(F,'w'))
