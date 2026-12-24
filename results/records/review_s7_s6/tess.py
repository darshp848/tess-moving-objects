import numpy as np, json, sys, os, io, re, requests
sys.path.insert(0,'/home/user/review7'); import orb
from astropy.io import fits; from astropy.wcs import WCS, Sip
B='https://stpubdata.s3.amazonaws.com/'; UA={'User-Agent':'research-script/1.0'}
def hdr(sec,cam,ccd):
    f='/home/user/tess_cache/known/hdr_s%04d_%d_%d.json'%(sec,cam,ccd); g='/home/user/review7/hdr_s%04d_%d_%d.json'%(sec,cam,ccd)
    if os.path.exists(f): return json.load(open(f))['header']
    if os.path.exists(g): return json.load(open(g))
    days=[]
    for y in re.findall('<Prefix>(tess/public/ffi/s%04d/\\d+/)</Prefix>'%sec,requests.get(B,params={'list-type':'2','prefix':'tess/public/ffi/s%04d/'%sec,'delimiter':'/'},headers=UA,timeout=60).text):
        days+=re.findall('<Prefix>(%s\\d+/)</Prefix>'%y,requests.get(B,params={'list-type':'2','prefix':y,'delimiter':'/'},headers=UA,timeout=60).text)
    days=sorted(days); h=None
    for d in [days[len(days)//2+o] for o in (3,-3,5,-5,7)]:
        ks=re.findall('<Key>(.*?ffic.fits)</Key>',requests.get(B,params={'list-type':'2','prefix':'%s%d-%d/'%(d,cam,ccd)},headers=UA,timeout=60).text)
        for k in ks[::9]:
            r=requests.get(B+k,headers={'Range':'bytes=0-120000',**UA},timeout=60)
            if r.status_code>=300 or r.content[:6]!=b'SIMPLE': continue
            h=fits.open(io.BytesIO(r.content),lazy_load_hdus=True,ignore_missing_end=True)[1].header
            if 'CRVAL1' in h: break
        if h is not None and 'CRVAL1' in h: break
    assert 'CRVAL1' in h
    H={c.keyword:c.value for c in h.cards if c.keyword and c.keyword not in('COMMENT','HISTORY','')}
    H['_key']=k; json.dump(H,open(g,'w')); return H
def wcs(sec,cam,ccd):
    H=hdr(sec,cam,ccd); h=fits.Header()
    for k,v in H.items():
        if k[0]!='_' and len(k)<=8:
            try: h[k]=v
            except Exception: pass
    w=WCS(h).celestial
    if w.sip is not None: w.sip=Sip(w.sip.a,w.sip.b,w.sip.ap,w.sip.bp,w.sip.crpix-np.array([44.,0]))
    w.wcs.crpix[0]-=44; return w,H
def pix(st,t0,sec,cam,ccd,btjd):
    w,H=wcs(sec,cam,ccd); jd=np.atleast_1d(btjd)+2457000.0; P=orb.Prop(st,t0,jd.min(),jd.max()); ob=orb.tess_pos(jd); a,d,r=orb.radec(P,jd,ob)
    x,y=w.all_world2pix(a,d,0); return x,y,a,d
if __name__=='__main__':
    for a in sys.argv[1:]:
        s=tuple(map(int,a.split(','))); w,H=wcs(*s); print(s,H.get('_key'),H.get('TSTART'),H['CRVAL1'],H['CRVAL2'])
