# Fixed-star veto (R6): read a band of rows of the PS1 deep stack by HTTP range requests, matched-filter it,
# and read it at the sky place of each peak for the time of each warp.
import sys, os, json, glob, io, subprocess, numpy as np, time
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits
from lib import *
STK='/tmp/claude-0/s/710951617327/scratchpad/chk/stk/'
BASE='https://ps1images.stsci.edu/rings.v3.skycell/'
def rng(url,a,b):
    for k in range(4):
        r=subprocess.run(['curl','-s','-m','120','-A','research-client/1.0','-r',f'{a}-{b}',url],capture_output=True)
        if r.returncode==0 and len(r.stdout)==b-a+1: return r.stdout
        time.sleep(2*(k+1))
    raise IOError('range failed '+url)
def static_filter(filters):
    f=set(filters)
    if 'i' in f: return 'z'
    return 'i'
def get_band(cell,flt,rlo,rhi):
    """rows rlo..rhi-1 of the stack. Returns (linear image, header)"""
    pc,sc=cell.split('.'); fn=f'{STK}{cell}.{flt}.{rlo}.{rhi}.npz'
    if os.path.exists(fn):
        z=np.load(fn,allow_pickle=True); return z['img'],z['hdr'].item()
    url=f'{BASE}{pc}/{sc}/rings.v3.skycell.{cell}.stk.{flt}.unconv.fits'
    hb=rng(url,0,2880*14-1)
    # find end of primary and extension headers
    def endblock(buf,start):
        i=start
        while True:
            blk=buf[i:i+2880]
            if any(blk[j:j+8]==b'END     ' for j in range(0,2880,80)): return i+2880
            i+=2880
    p_end=endblock(hb,0); e_end=endblock(hb,p_end)
    eh=fits.Header.fromstring(hb[p_end:e_end].decode('latin1'))
    nrow=eh['NAXIS2']; rlo=max(0,rlo); rhi=min(nrow,rhi)
    desc=np.frombuffer(rng(url,e_end+8*rlo,e_end+8*rhi-1),dtype='>i4').reshape(-1,2)
    heap0=e_end+eh.get('THEAP',eh['NAXIS1']*eh['NAXIS2'])
    a=int(desc[:,1].min()); b=int((desc[:,1]+desc[:,0]).max())
    heap=rng(url,heap0+a,heap0+b-1)
    # build a small valid compressed FITS holding only these rows
    n=rhi-rlo; h2=eh.copy(); h2['NAXIS2']=n; h2['ZNAXIS2']=n; h2['PCOUNT']=len(heap)
    if 'THEAP' in h2: del h2['THEAP']
    d2=desc.copy(); d2[:,1]-=a
    body=d2.astype('>i4').tobytes()+heap; body+=b'\0'*((-len(body))%2880)
    hs=h2.tostring(); hs+=' '*((-len(hs))%2880)
    raw=hb[:p_end]+hs.encode('latin1')+body
    hd=fits.open(io.BytesIO(raw),do_not_scale_image_data=False)[1]
    v=hd.data.astype('f8'); H=hd.header
    aa=2.5/np.log(10)
    img=H['BOFFSET']+2*H['BSOFTEN']*np.sinh(v/aa)
    hdr=dict(CRPIX1=eh['CRPIX1'],CRPIX2=eh['CRPIX2'],EXPTIME=eh['EXPTIME'],rlo=rlo,rhi=rhi,bytes=len(heap),NINPUTS=eh.get('NINPUTS'))
    np.savez_compressed(fn,img=img.astype('f4'),hdr=hdr)
    return img,hdr
def do_night(fn):
    o=json.load(open(fn)); obj,nt=o['object'],o['night']
    if 'error' in o: return None
    if not o['peaks'] and o['at_pred']['nuse']==0: return None
    w0=o['warps'][0]; sf=static_filter(o['filters']); cell=w0['cell']
    res=dict(static_filter=sf,cell=cell)
    try:
        # need stack CRPIX first: fetch with rows guessed after header; do two-step
        pc,sc=cell.split('.')
        hfn=f'{STK}{cell}.{sf}.hdr.json'
        if os.path.exists(hfn): hh=json.load(open(hfn))
        else:
            url=f'{BASE}{pc}/{sc}/rings.v3.skycell.{cell}.stk.{sf}.unconv.fits'
            hb=rng(url,0,2880*14-1).decode('latin1')
            i=hb.index('XTENSION'); eh=fits.Header.fromstring(hb[i:hb.index('END'+' '*77,i)+80])
            hh=dict(CRPIX1=eh['CRPIX1'],CRPIX2=eh['CRPIX2']); json.dump(hh,open(hfn,'w'))
        oy=hh['CRPIX2']-w0['crpix'][1]; ox=hh['CRPIX1']-w0['crpix'][0]
        rlo=int(np.floor(o['y0']+oy))-12; rhi=int(np.ceil(o['y1']+oy))+12
        img,H=get_band(cell,sf,rlo,rhi)
    except Exception as ex:
        res['error']=str(ex)[:200]; return obj,nt,res
    good=np.isfinite(img); img=np.where(good,img,0.0); bg=background(img,good); img=np.where(good,img-bg,0.0)
    D=dict(img=img,good=good); flux,err,cov,sc_=mf(D,1.3/PX)
    fexp=10**(-0.4*(PRED[obj][sf]-(25+2.5*np.log10(H['EXPTIME']))))
    st=flux/fexp; se=err/fexp
    from scipy import ndimage
    T0=np.array(o['T0']); res.update(stack_exptime=H['EXPTIME'],rows=[H['rlo'],H['rhi']],offset=[ox,oy],stack_5sig_mag=float(PRED[obj][sf]-2.5*np.log10(5*np.nanmedian(se[cov>0.95]))))
    out=[]
    for k,p in enumerate(o['peaks']):
        if 'a_i' not in p: continue
        ws=[];vals=[];sns=[]
        for i,w in enumerate(o['warps']):
            if not p['used'][i]: continue
            X=p['x']-T0[0]+w['T'][0]+ox; Y=p['y']-T0[1]+w['T'][1]+oy-H['rlo']
            c=[[Y],[X]]
            cv=ndimage.map_coordinates(cov,c,order=1,cval=0.0)[0]
            if cv<0.7: vals.append(np.nan); sns.append(np.nan)
            else:
                v=ndimage.map_coordinates(st,c,order=1)[0]; e=ndimage.map_coordinates(se,c,order=1)[0]
                vals.append(v); sns.append(v/e)
            ws.append(1/p['s_i'][i]**2)
        vals=np.array(vals); ws=np.array(ws)
        if not len(vals) or not np.isfinite(vals).all(): out.append(dict(k=k,static=None)); continue
        S=float((vals*ws).sum()/ws.sum())
        out.append(dict(k=k,static=S,ratio=S/p['A'],static_sn_max=float(np.nanmax(sns)),veto=bool(S>=0.3*p['A'])))
    res['peaks']=out
    return obj,nt,res
if __name__=='__main__':
    os.makedirs(STK,exist_ok=True)
    fns=sorted(glob.glob(WORK+'p4_5????.json')+glob.glob(WORK+'s17_5????.json'))
    fns=[f for f in fns if '_static' not in f and '_gaia' not in f]
    if len(sys.argv)>1: fns=[f for f in fns if any(s in f for s in sys.argv[1:])]
    def run(f):
        t=time.time(); r=do_night(f)
        if r is None: print(os.path.basename(f),'no data',flush=True); return
        obj,nt,res=r; json.dump(res,open(WORK+f'{obj}_{nt}_static.json','w'))
        tg=[q for q in res.get('peaks',[])]
        print(obj,nt,res.get('static_filter'),res.get('cell'),res.get('error','ok'),'lim %.1f'%res.get('stack_5sig_mag',0),'npk',len(tg),'t %.0fs'%(time.time()-t),flush=True)
    with ThreadPoolExecutor(2) as ex: list(ex.map(run,fns))
