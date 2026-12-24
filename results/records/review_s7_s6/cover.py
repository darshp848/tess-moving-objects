import numpy as np, sys, re, os, json, time, requests
from concurrent.futures import ThreadPoolExecutor
name=sys.argv[1]; L=json.load(open(name+'_explist.json')); V='https://www.legacysurvey.org/viewer/'; UA={'User-Agent':'research-script/1.0'}
def q(e):
    out={}
    for layer in ('ls-dr11','ls-dr10'):
        f='lst/%s_cov_%s_%s.txt'%(name,layer,e['exp'])
        if os.path.exists(f): t=open(f).read()
        else:
            t=None
            for k in range(3):
                try:
                    r=requests.get(V+'exposures/',params=dict(ra='%.5f'%e['ra'],dec='%.5f'%e['dec'],layer=layer),headers=UA,timeout=60)
                    if r.status_code in(200,500): t=r.text if r.status_code==200 else 'HTTP 500'; open(f,'w').write(t); break
                except Exception: pass
                time.sleep(2+3*k)
        if not t: continue
        rows=re.findall(r'/viewer/ccd/%s/(decam-\d+-\w+)\.xhtml.*?(c4d_\d{6}_\d{6})_\w+?_(\w+?)_'%layer,t,re.S)
        me=[c for c,x,f_ in rows if x==e['exp']]
        if me: out[layer]=dict(ccd=me[0],others=sorted(set((c,x,f_) for c,x,f_ in rows if x[4:10]!=e['exp'][4:10])))
    return out
with ThreadPoolExecutor(4) as ex: R=list(ex.map(q,L))
C=[dict(e,cover=r) for e,r in zip(L,R) if r]
json.dump(C,open(name+'_cover.json','w')); print('exposures that hold the predicted place on a served CCD:',len(C))
for e in C: print(e['exp'],e['filt'],'%.5f %.6f %.6f'%(e['mjd'],e['ra'],e['dec']),{k:(v['ccd'],len(v['others'])) for k,v in e['cover'].items()})
