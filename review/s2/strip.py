"""Own loader: a strip of Sector 2 camera 1 CCD 3 calibrated FFIs around the track of the z 28.7 peak.
Reads only the header block and the needed rows of each file by HTTP Range. Reviewer's code, not the pipeline's."""
import requests, re, io, sys, json, time, threading, numpy as np
from concurrent.futures import ThreadPoolExecutor
import os
B='https://stpubdata.s3.amazonaws.com/'; OUT=os.environ.get('RDIR','/home/user/work-r/s2/')
Y0=int(os.environ.get('RY0',1300)); Y1=Y0+int(os.environ.get('RH',112)); X0=int(os.environ.get('RX0',1200))+44; X1=X0+700      # full-frame 0-based rows and columns
tls=threading.local()
def get(url,**k):
    if not hasattr(tls,'s'): tls.s=requests.Session(); tls.s.headers['User-Agent']='python-requests'
    for i in range(6):
        try:
            r=tls.s.get(url,timeout=(10,60),**k); r.raise_for_status(); return r
        except Exception as e:
            if i==5: raise
            time.sleep(1+2*i)
def ls(prefix,delim=None):
    out,tok=[],None
    while True:
        q={'list-type':'2','prefix':prefix}
        if delim:q['delimiter']=delim
        if tok:q['continuation-token']=tok
        r=get(B,params=q).text
        out+=re.findall('<CommonPrefixes><Prefix>(.*?)</Prefix>',r) if delim else re.findall('<Key>(.*?)</Key>',r)
        m=re.search('<NextContinuationToken>(.*?)</Next',r)
        if not m:return out
        tok=m[1]
def one(key):
    h=get(B+key,headers={'Range':'bytes=0-20159'}).content.decode('ascii','replace')
    cards={}
    for i in range(2880,20160,80):
        c=h[i:i+80]
        if c[8]=='=' : cards[c[:8].strip()]=c[10:].split('/')[0].strip().strip("'").strip()
    assert int(cards['NAXIS1'])==2136 and int(cards['NAXIS2'])==2078
    a=20160+Y0*2136*4; b=20160+Y1*2136*4-1
    d=np.frombuffer(get(B+key,headers={'Range':f'bytes={a}-{b}'}).content,'>f4').reshape(Y1-Y0,2136)[:,X0:X1].astype('f4')
    return cards,d
if __name__=='__main__':
    days=[d for y in ls('tess/public/ffi/s0002/','/') for d in ls(y,'/')]
    keys=sorted(k for d in days for k in ls(f'{d}1-3/') if k.endswith('ffic.fits'))
    print(len(keys),'frames',flush=True)
    cube=np.zeros((len(keys),Y1-Y0,X1-X0),'f4'); meta=[None]*len(keys); t0=time.time(); done=[0]
    def job(i):
        c,d=one(keys[i]); cube[i]=d; meta[i]=dict(key=keys[i],**c); done[0]+=1
        if done[0]%100==0: print(done[0],round(time.time()-t0),'s',flush=True)
    with ThreadPoolExecutor(8) as p: list(p.map(job,range(len(keys))))
    np.save(OUT+'strip.npy',cube); json.dump(meta,open(OUT+'meta.json','w'))
    print('done',cube.shape,flush=True)
