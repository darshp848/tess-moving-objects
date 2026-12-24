# neighbouring CCDs of the same exposures: fill chip gaps
import sys,re,json,time,glob,numpy as np
while 'DONE' not in open('fetch.log').read(): time.sleep(2)
src=open('fetch.py').read().split('jobs=[];later=[]')[0]; exec(src)
sci=[];tm=[]
for k,q in L.items():
    fin={}
    for f in glob.glob(f'cut/{k}__*.npz'):
        z=np.load(f); fin.setdefault(str(z['name']),[]).append(np.isfinite(z['im'][200:841,200:841]).mean())
    need={n for n,v in fin.items() if sum(v)<.98}
    if not need: continue
    have={str(np.load(f)['ccd']) for f in glob.glob(f'cut/{k}__*.npz')}; new={}
    for a,b in((-1,-1),(-1,1),(1,-1),(1,1)):
        ra=q['ra']+a*78/3600/np.cos(np.radians(q['de'])); de=q['de']+b*78/3600
        t=get('https://www.legacysurvey.org/viewer/exposures/',dict(ra=f'{ra:.5f}',dec=f'{de:.5f}',layer='ls-dr10')).text
        for c,n in re.findall(r'/viewer/ccd/ls-dr10/(decam-\d+-\w+)\.xhtml.*?(c4d_\d{6}_\d{6})',t):
            if n in need and c not in have: new[c]=n
    print(k,'need',len(need),'new ccds',len(new),flush=True)
    for c,n in new.items(): (sci if n==k else tm).append((k,c,n,q['ra'],q['de']))
print('jobs',len(sci),len(tm),flush=True)
with ThreadPoolExecutor(2) as ex: list(ex.map(one,sci+tm))
print('DONE2')
