"""List of NOIRLab images (all instruments) whose field holds part of the predicted places at the time of the image. List only."""
from common import *
C,S=cloud(1500,-420,420); m0=C.T0-2400000.5; seen={}; out={}
def ask(k):
    fn=D+f'sia_{k[0]}_{k[1]}.xml'
    if not os.path.exists(fn):
        t=A.get('https://datalab.noirlab.edu/sia/calibrated_all',dict(POS=f'{k[0]/4:.4f},{k[1]/4:.4f}',SIZE=.3),timeout=150).text
        if 'QUERY_STATUS' not in t or 'value="OK"' not in t: raise RuntimeError(t[:200])
        open(fn,'w').write(t)
    t=open(fn).read(); fl=re.findall(r'<FIELD[^>]*?name="([^"]*)"',t); return [dict(zip(fl,re.findall(r'<TD>(.*?)</TD>',r,re.S))) for r in re.findall(r'<TR>(.*?)</TR>',t,re.S)]
G={}
for d in np.arange(-240,241,5.):
    U=C.at(m0+d); a,b=known.unit2sky(U)
    for x,y in set(zip(np.round(a*4).astype(int),np.round(b*4).astype(int))): G.setdefault((x,y),[]).append(d)
print('places to ask',len(G),flush=True)
def one(k):
    try: return k,ask(k)
    except Exception as e: return k,str(e)[:100]
bad=[]
with ThreadPoolExecutor(4) as p:
    for n,(k,r) in enumerate(p.map(one,sorted(G))):
        if isinstance(r,str): bad.append((k,r)); continue
        if n==0 and r: print(r[0])
        for q in r: seen[q.get('access_url','')]=q
        if n%20==0: print(n,len(seen),flush=True)
print('no answer',bad); json.dump(list(seen.values()),open(D+'sia_all.json','w')); print('rows',len(seen))
