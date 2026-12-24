# Extra information, not a rule: deep stack in the SAME filter as the night, read at the sky place of the best target peak.
# A moving object leaves at most (its exposures of that night / all inputs) of its flux there. A fixed source leaves all of it.
import json, os, numpy as np
from scipy import ndimage
from lib import *
import static as S
R=json.load(open('results.json')); out={}
for r in R:
    tp=[p for p in (r.get('target_peaks') or []) if p['ok']]
    if not tp: continue
    p=max(tp,key=lambda q:q['sn']); obj,nt=r['object'],r['night']
    o=json.load(open(WORK+f'{obj}_{nt}.json')); T0=np.array(o['T0']); res=[]
    for flt in sorted(set(w['filter'] for w,u in zip(o['warps'],p['used']) if u)):
        w0=o['warps'][0]; cell=w0['cell']
        try:
            hh=None; hfn=f'{S.STK}{cell}.{flt}.hdr.json'
            if not os.path.exists(hfn):
                pc,sc=cell.split('.'); hb=S.rng(f'{S.BASE}{pc}/{sc}/rings.v3.skycell.{cell}.stk.{flt}.unconv.fits',0,2880*14-1).decode('latin1')
                from astropy.io import fits
                i=hb.index('XTENSION'); eh=fits.Header.fromstring(hb[i:hb.index('END'+' '*77,i)+80]); json.dump(dict(CRPIX1=eh['CRPIX1'],CRPIX2=eh['CRPIX2']),open(hfn,'w'))
            hh=json.load(open(hfn)); ox=hh['CRPIX1']-w0['crpix'][0]; oy=hh['CRPIX2']-w0['crpix'][1]
            ylo=int(p['y']+oy)-150; img,H=S.get_band(cell,flt,ylo,ylo+300)
        except Exception as ex: res.append(dict(filter=flt,error=str(ex)[:100])); continue
        good=np.isfinite(img); img=np.where(good,img,0.0); img=np.where(good,img-background(img,good),0.0)
        flux,err,cov,sc=mf(dict(img=img,good=good),1.3/PX); fexp=10**(-0.4*(PRED[obj][flt]-(25+2.5*np.log10(H['EXPTIME']))))
        vals=[];sn=[]
        for w,u in zip(o['warps'],p['used']):
            if not u or w['filter']!=flt: continue
            c=[[p['y']-T0[1]+w['T'][1]+oy-H['rlo']],[p['x']-T0[0]+w['T'][0]+ox]]
            if ndimage.map_coordinates(cov,c,order=1)[0]<0.7: continue
            vals.append(ndimage.map_coordinates(flux,c,order=1)[0]/fexp); sn.append(vals[-1]*fexp/ndimage.map_coordinates(err,c,order=1)[0])
        nn=sum(1 for w,u in zip(o['warps'],p['used']) if u and w['filter']==flt)
        res.append(dict(filter=flt,n_inputs=H.get('NINPUTS'),n_night=nn,stack_A=float(np.mean(vals)) if vals else None,stack_sn=float(np.max(sn)) if sn else None,night_A=p['A'],
                        expected_if_mover=nn/H['NINPUTS']*p['A'] if H.get('NINPUTS') else None))
        print(obj,nt,res[-1],flush=True)
    out[f'{obj}_{nt}']=res
json.dump(out,open(WORK+'samefilter.json','w'),indent=1)
