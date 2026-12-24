import json, os, time, requests, sys; from concurrent.futures import ThreadPoolExecutor
S='/tmp/claude-0/s/710951617327/scratchpad/'; D=S+'lco4/'; os.makedirs(D,exist_ok=True); K=json.load(open('/home/user/tess-moving-objects/results/archive/p4_lco_frames.json'))
def one(k):
    f=D+k['name']+'.fits.fz'
    if os.path.exists(f): return
    for t in range(5):
        try:
            v=requests.get('https://archive-api.lco.global/frames/',params=dict(basename_exact=k['name'],limit=5),timeout=60).json()['results']; v=[x for x in v if x['basename']==k['name']]; r=requests.get(v[0]['url'],timeout=120); r.raise_for_status(); open(f+'.t','wb').write(r.content); os.rename(f+'.t',f); return
        except Exception as e: err=type(e).__name__+' '+str(e)[:60]; time.sleep(2+2*t)
    print(k['name'],err,flush=True)
with ThreadPoolExecutor(4) as ex: list(ex.map(one,K))
print('done',len(os.listdir(D)),flush=True)
