"""Rule 4: aperture S/N at the measured position in images of other nights.
usage: other.py datadir list.json out.json raw1.json raw2.json ... -- PLACE:KEY ..."""
import sys,json,os,importlib.util
import numpy as np
a=sys.argv[1:]; i=a.index('--'); D,LF,OUT=a[:3]; raws=a[3:i]; jobs=a[i+1:]
sys.argv=['m',D,LF,'-']; sp=importlib.util.spec_from_file_location('mm',os.path.join(os.path.dirname(os.path.abspath(__file__)),'measure.py')); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
R={e['id']:e for f in raws for e in json.load(open(f))}
GK={'M01':'1320908-N18','M31':'960161-S26','M02':'960161-S26','M03':'289885-N19','M04':'414278-N14','M18':'862902-N3','M10':'420185-N1','M24':'420185-N1','M11':'286349-S5','M16':'193623-N20'}
out=[]
def ln(s,t):
    if not os.path.lexists(t): os.symlink(s,t)
for j in jobs:
    p,k=j.split(':')
    if k.startswith('cfht'): ln(f'{D}/on-{k}.fits',f'{D}/{k}.fits') if os.path.exists(f'{D}/on-{k}.fits') else None
    else:
        ln(f'{D}/on-{k}.fits',f'{D}/im-{k}.fits'); ln(f'{D}/on-{k}.fits',f'{D}/dq-{k}.fits')
        for c in('gaia','ps'): ln(f'{D}/{c}-{GK[p]}.csv',f'{D}/{c}-{k}.csv')
    try: C=m.load(k)
    except Exception as x: print('FAILED',j,repr(x)); continue
    for t in R[p]['sources'][:1]:
        x,y=map(float,C.s2p(t['ra_deg'],t['dec_deg'])); f=C.fwhm
        g=np.isfinite(C.PX); ax=np.r_[C.gx,C.PX[g]]; ay=np.r_[C.gy,C.PY[g]]
        B=m.blanks(C.im,x,y,ax,ay,C.pix,300,6/C.pix,75/C.pix,3.2/C.pix+f,int(6*f))
        v=np.array([m.ap(C.im,q,r,C.r,C.ri,C.ro) for q,r in B]); v=v[np.isfinite(v)]; md=np.median(v); s=1.4826*np.median(abs(v-md)); s=np.std(v[abs(v-md)<4*s])
        fl=m.ap(C.im,x,y,C.r,C.ri,C.ro); q=1/C.pix; n=6; gr=[(q*u/n,q*w/n) for u in range(-n,n+1) for w in range(-n,n+1) if u*u+w*w<=n*n]
        mx=max(m.ap(C.im,x+u,y+w,C.r,C.ri,C.ro) for u,w in gr)
        o=dict(id=p,other=k,band=C.band,utc=C.mid,snr_at_place=round(fl/s,2),max_snr_within_1arcsec=round(mx/s,2),limit_5sigma_mag=round(float(C.zp-2.5*np.log10(5*s)),2),our_mag=t['mag'],our_band=R[p]['band'],expected_snr_same_band=round(float(10**(-.4*(t['mag']-C.zp))/s),1))
        out.append(o); print(o,flush=True)
json.dump(out,open(OUT,'w'),indent=1)
