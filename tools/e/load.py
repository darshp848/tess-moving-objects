"""Worker E loader: stream the calibrated FFIs of one CCD-sector into 1 h mean bins (no raw frame is kept).
usage: load.py SECTOR CAM CCD OUTDIR"""
import sys,re,io,json,time,threading,os
import numpy as np, requests
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits
B='https://stpubdata.s3.amazonaws.com/'
tls=threading.local()
def sess():
    if not hasattr(tls,'s'): tls.s=requests.Session()
    return tls.s
def get(url,**k):
    for i in range(5):
        try:
            r=sess().get(url,timeout=(10,60),**k); r.raise_for_status(); return r
        except Exception as e:
            if i==4: raise
            time.sleep(1+2*i)
def listing(pre,delim=''):
    out=[];tok=None
    while True:
        p={'list-type':'2','prefix':pre}
        if delim:p['delimiter']=delim
        if tok:p['continuation-token']=tok
        x=get(B,params=p).text
        out+=re.findall(r'<CommonPrefixes><Prefix>(.*?)</Prefix>' if delim else r'<Key>(.*?)</Key>',x)
        m=re.search(r'<NextContinuationToken>(.*?)<',x)
        if not m: return out
        tok=m[1]
def ffis(s,c,d):
    days=[]
    for y in listing(f'tess/public/ffi/s{s:04d}/','/'): days+=listing(y,'/')
    with ThreadPoolExecutor(8) as ex: r=list(ex.map(lambda q:listing(f'{q}{c}-{d}/'),days))
    return sorted(k for q in r for k in q if k.endswith('_ffic.fits'))
def frame(key):
    try: raw=get(B+key,headers={'Range':'bytes=0-18199999'}).content
    except Exception as e: return key,None,repr(e)
    with fits.open(io.BytesIO(raw),lazy_load_hdus=True,memmap=False) as h:
        a=h[1].header; hd=a.copy()
        off=h[1].fileinfo()['datLoc']
    n1,n2=hd['NAXIS1'],hd['NAXIS2']
    A=np.frombuffer(raw,'>f4',n1*n2,off).reshape(n2,n1)[:2048,44:2092].astype('f4')
    return key,hd,A
def main():
    s,c,d=map(int,sys.argv[1:4]); out=sys.argv[4]; os.makedirs(out,exist_ok=True)
    if os.path.exists(out+'/bins.json'): print('already loaded'); return
    keys=ffis(s,c,d); print(len(keys),'frames',flush=True)
    t0=time.time(); rows=[]; cur=None; acc=None; bins=[]; hdr=None; skipped=0
    f=open(out+'/cube.f4','wb')
    def close():
        nonlocal cur,acc
        if cur is None: return
        n=np.maximum(acc[1],1); im=acc[0]/n; im[acc[1]==0]=np.nan
        im.astype('f4').tofile(f); bins.append(dict(t=float(np.mean(acc[2])),n=len(acc[2]))); cur=None
    with ThreadPoolExecutor(8) as ex:
        for i0 in range(0,len(keys),32):
            for key,h,A in ex.map(frame,keys[i0:i0+32]):
                if h is None: print('lost',key,A,flush=True); skipped+=1; continue
                if h.get('DQUALITY',0)!=0: skipped+=1; continue
                t=(h['TSTART']+h['TSTOP'])/2; b=int(np.floor(t*24))
                if b!=cur:
                    close(); cur=b; acc=[np.zeros((2048,2048)),np.zeros((2048,2048),'i2'),[]]
                g=np.isfinite(A); acc[0]+=np.where(g,A,0); acc[1]+=g; acc[2].append(t)
                if hdr is None or i0<=len(keys)//2: hdr=h
            print(f'{i0+32}/{len(keys)} bins {len(bins)} skipped {skipped} {time.time()-t0:.0f}s',flush=True)
    close(); f.close()
    hdr.tofile(out+'/wcs.hdr',sep='\n',overwrite=True,padding=False,endcard=False)
    json.dump(dict(sector=s,cam=c,ccd=d,bins=bins,skipped=skipped,frames=len(keys)),open(out+'/bins.json','w'))
main()
