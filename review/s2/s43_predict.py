"""Where the ladder of orbits lands on Sector 44 camera 1 CCD 4 (headers only, no pixels)."""
import sys,json,re,numpy as np,requests,warnings
warnings.filterwarnings('ignore')
sys.path.insert(0,'/home/user/tess-moving-objects/review/s2')
import eph
from strip import ls,get,B
from astropy.io import fits
from astropy.wcs import WCS
R='/home/user/tess-moving-objects/review/s2/'; L=json.load(open(R+'s44_orbits.json')); T0=L['T0']
days=[d for y in ls('tess/public/ffi/s0043/','/') for d in ls(y,'/')]
keys=sorted(k for d in days for k in ls(f'{d}2-1/') if k.endswith('ffic.fits')); print(len(keys),'frames in S43 2-1')
def hdr(key):
    h=get(B+key,headers={'Range':'bytes=0-23039'}).content.decode('ascii','replace'); c={}
    n_end=[i for i in range(0,len(h),80) if h[i:i+8]=='END     ']
    for i in range(2880,n_end[1] if len(n_end)>1 else len(h),80):
        x=h[i:i+80]
        if x[8]=='=': c[x[:8].strip()]=x[10:].split('/')[0].strip().strip("'").strip()
    return c,[(e//2880+1)*2880 for e in n_end]
sel=[keys[5],keys[len(keys)//4],keys[len(keys)//2+7],keys[3*len(keys)//4],keys[-6]]; H=[hdr(k) for k in sel]
print('header ends (data start of image HDU):',[h[1] for h in H][:2],'NAXIS',H[0][0]['NAXIS1'],H[0][0]['NAXIS2'])
def mk(c):
    h=fits.Header()
    for k,v in c.items():
        if k in('XTENSION','EXTNAME','CHECKSUM','INHERIT','SIMDATA','BACKAPP','DEADAPP','VIGNAPP') or k.endswith('P') and k[:5] in('CRPIX','CRVAL','CDELT','CTYPE','CUNIT','WCSNA','WCSAX'): continue
        try: h[k]=int(v)
        except ValueError:
            try: h[k]=float(v)
            except ValueError: h[k]=v
    h['NAXIS']=2; return WCS(h)
t=np.array([2457000+(float(h[0]['TSTART'])+float(h[0]['TSTOP']))/2-float(h[0]['BARYCORR']) for h in H]); W=[mk(h[0]) for h in H]
print('BTJD',[round(x-2457000,2) for x in t],'BARYCORR min',[round(float(h[0]['BARYCORR'])*1440,2) for h in H])
S=eph.Sys(T0-30,t.max()+30); tess=eph.vectors('-95',t.min()-1,t.max()+1,'10m'); tess0=eph.vectors('-95',T0-1,T0+1,'10m'); Rt=tess(t)[:,:3]
out=[]
for o in L['orbits']:
    ra,dec,d,ve,vq,vr=o['p']; a,b=np.radians([ra,dec]); n=np.array([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)]); e=np.array([-np.sin(a),np.cos(a),0]); q=np.cross(n,e)
    s=np.r_[tess0(T0)[:3]+d*n,ve*e+vq*q+vr*n]; ep=T0-d/eph.C; sol=S.prop(s,ep,(ep-1,t.max()+2)); rr,dd,D=eph.observe(sol,t,Rt)
    xy=np.array([W[i].all_world2pix([[rr[i],dd[i]]],0)[0] for i in range(len(t))]); o['s44']=dict(ra=list(rr),dec=list(dd),x=list(xy[:,0]-44),y=list(xy[:,1]),dist=list(D)); out.append(o)
    print('a %.2f: start %.0f %.0f  mid %.0f %.0f  end %.0f %.0f ; mid RA %.3f Dec %.3f dist %.2f'%(o['a'],xy[0,0]-44,xy[0,1],xy[2,0]-44,xy[2,1],xy[4,0]-44,xy[4,1],rr[2],dd[2],D[2]))
print('lead (rule 5): start 433 1650, middle 412 1484, end 388 1293; mid RA 48.301 Dec 15.569')
json.dump(dict(T0=T0,orbits=out,t=list(t),keys=sel),open(R+'s43_predict.json','w'))
