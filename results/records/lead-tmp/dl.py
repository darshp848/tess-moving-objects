import requests,re,time
from concurrent.futures import ThreadPoolExecutor
B='https://stpubdata.s3.amazonaws.com/'
def ls(p,d=None):
  out=[];tok=None
  while 1:
    q={'list-type':'2','prefix':p}
    if d:q['delimiter']=d
    if tok:q['continuation-token']=tok
    r=requests.get(B,params=q,timeout=30).text
    out+=re.findall('<Key>(.*?)</Key>',r)+re.findall('<CommonPrefixes><Prefix>(.*?)</Prefix>',r)
    m=re.search('<NextContinuationToken>(.*?)</Next',r)
    if not m:return out
    tok=m[1]
print(ls('tess/public/ffi/s0019/','/')); d=ls('tess/public/ffi/s0019/2019/','/');print(len(d),d[:3],d[-2:])
k=ls(d[3]+'1-1/');print(len(k),k[:4])
k=[x for x in k if 'ffic' in x]
S=requests.Session()
for w in (4,8):
  t=time.time()
  with ThreadPoolExecutor(w) as p: r=list(p.map(lambda u:S.get(B+u,headers={'Range':'bytes=0-17999999'}).content,k[:w*4]))
  n=sum(map(len,r));print(w,n/1e6/(time.time()-t),'MB/s')
open('/tmp/a.fits','wb').write(r[0])
