import sys; from pk import *; P=np.load(W+f'cloud_{PKN}.npy'); O=json.load(open(W+f'cov1_{PKN}.json')); O.sort(key=lambda o:abs(o['mjd']-58395)); F=W+f'res1_{PKN}.json'; R=json.load(open(F)) if os.path.exists(F) else {}
print(PKN,'known',list(R))
for o,q in zip(O,pred(P,[o['mjd'] for o in O])):
    for x in o['chips']:
        k=o['image']+' '+x['chip']
        if k in R: continue
        t=time.time()
        try: R[k]=test(x,q[0],q[1],q[2])
        except Exception as e: print('FAILED',k,repr(e)[:200],flush=True); continue
        json.dump(R,open(F,'w')); print('   ',round(time.time()-t),'s',flush=True)
import resource; print('peak memory MB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024)
