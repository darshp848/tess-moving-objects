# Item 5: what does each weak night rest on? Masks near the place, bright fixed sources nearby (deep stack), single warps.
import json, os, sys, numpy as np
from astropy.io import fits
from scipy import ndimage
from lib import *
import static as S
R={(r['object'],r['night']):r for r in json.load(open('results.json'))}; N=nights(); out={}
BITS={1:'DETECTOR',2:'FLAT',4:'DARK',8:'BLANK',16:'CTE',32:'SAT',64:'LOW',256:'CR',512:'SPIKE',1024:'GHOST',2048:'STREAK',4096:'STARCORE',8192:'CONV.BAD',16384:'CONV.POOR'}
for key in [k for k in R if R[k].get('target_peaks') or (R[k].get('max_sn_in_ellipse') or 0)>=4.5]:
    obj,nt=key; r=R[key]; o=json.load(open(WORK+f'{obj}_{nt}.json')); T0=np.array(o['T0'])
    tp=r.get('target_peaks') or []
    if tp: p=max(tp,key=lambda q:q['sn'] if q['ok'] else q['sn']-100); px,py=p['x'],p['y']
    else: m=o['max_in_ellipse']; px=T0[0]-m['dE']/PX; py=T0[1]+m['dN']/PX
    res=dict(warps=[])
    for w in o['warps']:
        e=[e for e in N[key] if os.path.basename(e['image'])==w['file']][0]
        mk=fits.getdata(e['mask']); im=fits.getdata(e['image'])
        x=px-T0[0]+w['t'][0]; y=py-T0[1]+w['t'][1]; yy,xx=np.mgrid[0:mk.shape[0],0:mk.shape[1]]; d=np.hypot(xx-x,yy-y)*PX
        bad=~np.isfinite(im)|(((mk&0x3F7F)!=0)&(mk!=0x40))
        near=mk[d<5]; bits=sorted(set(BITS[b] for b in BITS if (near&b).any()))
        res['warps'].append(dict(file=w['file'][17:],bad_frac_2as=float(bad[d<2].mean()) if (d<2).any() else None,bad_frac_5as=float(bad[d<5].mean()) if (d<5).any() else None,
             dist_nearest_bad_as=float(d[bad].min()) if bad.any() else None,bits_within_5as=bits,
             spike_or_ghost_within_10as=bool(((mk[d<10]&(512|1024|2048))!=0).any())))
    # brightest fixed source within 15" in the deep stack used for R6
    st=json.load(open(WORK+f'{obj}_{nt}_static.json')) if os.path.exists(WORK+f'{obj}_{nt}_static.json') else {}
    if 'offset' in st:
        ox,oy=st['offset']; img,H=S.get_band(st['cell'],st['static_filter'],int(np.floor(o['y0']+oy))-12,int(np.ceil(o['y1']+oy))+12)
        good=np.isfinite(img); im2=np.where(good,img,0.0); im2=np.where(good,im2-background(im2,good),0.0)
        flux,err,cov,sc=mf(dict(img=im2,good=good),1.3/PX); zp=25+2.5*np.log10(H['EXPTIME'])
        X=px+ox; Y=py+oy-H['rlo']; yy,xx=np.mgrid[0:img.shape[0],0:img.shape[1]]; d=np.hypot(xx-X,yy-Y)*PX
        sn=flux/err; pk=(sn==ndimage.maximum_filter(sn,7))&(sn>5)&(d<20)
        src=sorted([(float(d[a,b]),float(zp-2.5*np.log10(flux[a,b]))) for a,b in zip(*np.nonzero(pk))])
        res['stack_filter']=st['static_filter']; res['fixed_sources_within_20as']=[(round(a,1),round(b,1)) for a,b in src]
        res['stack_masked_within_20as']=float((~good[d<20]).mean())
    out[f'{obj}_{nt}']=res
    print(obj,nt,r['verdict'],'| per warp bad2" bad5" nearest-bad" bits:',' ; '.join('%.2f %.2f %.1f %s%s'%(w['bad_frac_2as'] or 0,w['bad_frac_5as'] or 0,w['dist_nearest_bad_as'] or -1,'+'.join(w['bits_within_5as']),' SPIKE/GHOST<10"' if w['spike_or_ghost_within_10as'] else '') for w in res['warps']),
          '| fixed (%s) dist",mag:'%res.get('stack_filter'),res.get('fixed_sources_within_20as'),flush=True)
json.dump(out,open(WORK+'p4check.json','w'),indent=1)
