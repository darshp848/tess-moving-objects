# Same sky place on other nights: for the best peak of night X (sky place at the reference time), read the warps of every
# other night Y of the same object that cover that sky place. A fixed source would show there; a moving one would not.
import sys, json, os, numpy as np
from scipy import ndimage
from astropy.io import fits
from astropy.wcs import WCS
from lib import *
obj=sys.argv[1]
R=[r for r in json.load(open('results.json')) if r['object']==obj]
inp=json.load(open(INP)); N=nights()
places=[]   # (night, ra, dec, A, sn)
for r in R:
    tp=r.get('target_peaks') or []
    if not tp: continue
    p=max(tp,key=lambda q:q['sn'] if q['ok'] else q['sn']-100)
    o=json.load(open(WORK+f"{obj}_{r['night']}.json")); w0=o['warps'][0]
    e=[e for e in N[(obj,r['night'])] if os.path.basename(e['image'])==w0['file']][0]
    ra,de=[float(v) for v in WCS(fits.getheader(e['image'])).all_pix2world(p['x'],p['y'],0)]
    places.append(dict(night=r['night'],ra=ra,dec=de,A=p['A'],sn=p['sn'],ok=p['ok'],filters=r['filters']))
out={pl['night']:dict(pl,others=[]) for pl in places}
for r in R:
    Y=r['night']; fn=WORK+f'{obj}_{Y}.json'; o=json.load(open(fn))
    if 'error' in o: continue
    fwd={w['file']:w['fwhm_px'] for w in o['warps']}
    num={pl['night']:0.0 for pl in places}; den=dict(num); nw={pl['night']:0 for pl in places}
    for e in N[(obj,Y)]:
        b=os.path.basename(e['image'])
        if b not in fwd: continue
        h=fits.getheader(e['image']); W=WCS(h); todo=[]
        for pl in places:
            if pl['night']==Y: continue
            x,y=[float(v) for v in W.all_world2pix(pl['ra'],pl['dec'],0)]
            if 20<x<h['NAXIS1']-20 and 20<y<h['NAXIS2']-20: todo.append((pl,x,y))
        if not todo: continue
        D=load(e); flux,err,cov,sc=mf(D,fwd[b]); fexp=10**(-0.4*(PRED[obj][e['filter']]-D['zp']))
        for pl,x,y in todo:
            c=[[y],[x]]
            if ndimage.map_coordinates(cov,c,order=1)[0]<0.7: continue
            a=ndimage.map_coordinates(flux,c,order=1)[0]/fexp; s=ndimage.map_coordinates(err,c,order=1)[0]/fexp
            num[pl['night']]+=a/s**2; den[pl['night']]+=1/s**2; nw[pl['night']]+=1
    for pl in places:
        k=pl['night']
        if den[k]>0: out[k]['others'].append(dict(night=Y,filters=r['filters'],n_warps=nw[k],A=num[k]/den[k],sigA=den[k]**-0.5,sn=num[k]/den[k]**0.5))
json.dump(out,open(WORK+f'other_{obj}.json','w'),indent=1)
for k,v in out.items():
    print(obj,k,'SN %.1f A %.2f %s'%(v['sn'],v['A'],'ok' if v['ok'] else 'cutfail'),'| other nights at same sky:',' '.join('%s[%s,n%d] A=%.2f+-%.2f'%(q['night'],q['filters'],q['n_warps'],q['A'],q['sigA']) for q in v['others']) or 'none cover it')
