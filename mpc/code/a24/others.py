"""Other-night images of the same sky place (rule R3): choose up to 4 per exposure, same band first, nights apart, 1000 px cut-outs only."""
import sys,json,io,os,gzip,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects/mpc/code'); import fetch as f
from astropy.io import fits; from concurrent.futures import ThreadPoolExecutor as T
W=os.path.dirname(os.path.dirname(f.D))+'/../a24/'; W=os.path.normpath(W)+'/'
C=json.load(open(f.D+'../claimed.json'))['A24']; ALT=dict(g='gr',r='ri',i='ir',z='zir'); J={}; SEL={}
def crop(k):
    lay,i,x,y=J[k]; o=W+f'oth/{k}.npz'
    if os.path.exists(o): return
    try:
        q=[]
        for kind in('image','dq'):
            b=f.get(f.V+f'{kind}-data/{lay}/{i}',None,240).content; b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b; h=fits.open(io.BytesIO(b)); q.append(h)
        d=q[0][-1].data; Y,X=max(0,y-500),max(0,x-500); s=np.s_[Y:min(d.shape[0],y+500),X:min(d.shape[1],x+500)]; h=q[0][-1].header; h['CRPIX1']-=X; h['CRPIX2']-=Y
        np.savez(o,im=d[s].astype('f4'),dq=q[1][-1].data[s].astype('i2'),h=h.tostring(),h0=q[0][0].header.tostring()); print('got',k,flush=True)
    except Exception as e: print('FAIL',k,repr(e)[:150],flush=True)
for o in C:
    L=f.list_exposures(o['ra'],o['dec']); m=[e for e in L if e['name']==o['image']]
    if not m: print('not listed',o['image']); continue
    m=m[0]; ok=[e for e in L if abs(e['mjd']-m['mjd'])>.7 and 30<e['x']<2016 and 30<e['y']<4064 and e['filt'] in ALT[m['filt']] and e['exptime']>=.6*m['exptime']]
    ok.sort(key=lambda e:(ALT[m['filt']].index(e['filt']),-min(e['exptime'],200),e['mjd'])); s=[];n=set()
    for e in ok:
        t=int(e['mjd']-.2)
        if t in n: continue
        n.add(t); s.append(e)
        if len(s)==4: break
    SEL[o['image']]=[]
    for e in s:
        k=e['id']+'_%d_%d'%(round(e['x']/250),round(e['y']/250)); J.setdefault(k,(e['lay'],e['id'],e['x'],e['y'])); SEL[o['image']].append(dict(key=k,name=e['name'],filt=e['filt'],exptime=e['exptime'],mjd=e['mjd']))
json.dump(SEL,open(W+'others.json','w'),indent=1); print('exposures',len(SEL),'cut-outs',len(J),{k:len(v) for k,v in SEL.items() if len(v)<3},flush=True)
with T(3) as x: list(x.map(crop,J))
print('done')
