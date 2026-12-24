"""Step 2b, after the rule was pushed: the calibrated chips, masks and weights from the Legacy Surveys viewer. Four requests at a time."""
import sys,json,os,time,requests; from concurrent.futures import ThreadPoolExecutor
W=sys.argv[1]; L=json.load(open(W+'/dat/list.json')); P=['240401','210601_010217','180214','210220','210601_010557']; T=sorted({(o['image'],f"{o['expnum']}-{o['chip']}") for o in L if not o['before']},key=lambda k:next((i for i,p in enumerate(P) if k[0].startswith(p)),9))
def g(a):
    (im,t),kind=a; f=W+f'/img/{kind}_{t}.fits'; l='ls-dr11' if im.startswith('24') else 'ls-dr10'
    if os.path.exists(f): return
    for n in range(4):
        try:
            r=requests.get(f"https://www.legacysurvey.org/viewer/{'image' if kind=='im' else kind}-data/{l}/decam-{t}",headers={'User-Agent':'python-astro-client/1.0'},timeout=(15,150)); r.raise_for_status(); open(f+'.p','wb').write(r.content); os.rename(f+'.p',f); print(kind,t,len(r.content),flush=True); return
        except Exception as e: q=repr(e)[:150]; time.sleep(4*(n+1))
    print('FAILED',kind,t,q,flush=True)
with ThreadPoolExecutor(4) as x: list(x.map(g,[(t,k) for t in T for k in('im','dq','iv')]))
print('ALL',len(T))
