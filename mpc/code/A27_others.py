import json,os,requests,gzip,time
from concurrent.futures import ThreadPoolExecutor
R='./'
S=requests.Session(); S.headers['User-Agent']='astro-research-client/1.0'
E=json.load(open('aux/exposures.json')); P=json.load(open(R+'r/s0003_1_1_2023_1984_orbit.json'))['positions']
pos={}; [pos.setdefault(p['image'][4:10],(p['ra'],p['dec'],p['chip'],p['image'])) for p in P]; pos['170825']=(16.07077,-13.89572,'cfht_2165634','cfht')
own={}; [own.setdefault(p['image'][4:10],set()).add(p['band']) for p in P]; own['170825']={'g','r','i'}
mag=dict(g=22.5,r=21.9,i=21.6,z=21.5); near=dict(g='gr',r='rgi',i='irz',z='zi')
Q={}
for n,L in E.items():
  ra,de,ch,_=pos[n]
  for b0 in sorted(own[n]):
    c=[]
    for i,(y,c1,b) in L.items():
      if i[4:10]==n or b not in near[b0]: continue
      c.append((near[b0].index(b),i,y,c1,b))
    c.sort(key=lambda t:(t[0],t[1])); nights=set()
    for _,i,y,c1,b in c:
      if i[4:10] in nights: continue
      nights.add(i[4:10]); Q.setdefault(c1,{})
      Q[c1].setdefault(n,dict(night=n,ra=ra,dec=de,image=i,layer=y,oband=b,mag=mag,gaia=f'aux/gaia_{ch}.csv',ps=f'aux/ps_{n}.csv'))
      if len(nights)==5: break
json.dump({k:list(v.values()) for k,v in Q.items()},open('aux/others.json','w'),indent=0); print(len(Q))
def get(c):
  o=[]
  for k in('image','dq'):
    if os.path.exists(R+f'img/{c}.{k}.fits') or os.path.exists(f'chips/{c}.{k}.fits'): o.append('have'); continue
    y=list(Q[c].values())[0]['layer']
    for a in range(4):
      try:
        r=S.get(f'https://www.legacysurvey.org/viewer/{k}-data/{y}/{c}',timeout=90); b=r.content
        if r.status_code==200:
          b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b
          if b[:6]==b'SIMPLE': open(f'chips/{c}.{k}.fits.t','wb').write(b); os.rename(f'chips/{c}.{k}.fits.t',f'chips/{c}.{k}.fits'); o.append('ok'); break
        o.append(r.status_code); time.sleep(3*(a+1))
      except Exception as e: o.append(repr(e)[:40]); time.sleep(3*(a+1))
  return c,o
with ThreadPoolExecutor(3) as ex:
  for r in ex.map(get,sorted(Q)): print(*r,flush=True)
