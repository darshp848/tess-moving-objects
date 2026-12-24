import json; from orb import *; import dec,det,dlook
from scipy.optimize import curve_fit
r=json.load(open(D+'out/dl_c4d_190628_070202.json'))
for p in r['cands']:
    if p['inside']: print('first run, inside old region:',{k:(round(p[k],5) if isinstance(p[k],float) else p[k]) for k in ('ra','dec','E','N','sn','mag','width','others')})
c='decam-868085-S18'; k=dlook.cat(c,8.); a,w,h=dec.load(c); print('seeing fwhm px %.2f'%k['fw'])
def fwhm(ra,de,show=False):
    x,y=[int(round(float(v))) for v in w.all_world2pix(ra,de,0)]; s=a[y-8:y+9,x-8:x+9].astype(float); bg=np.median(s); s=s-bg; yy,xx=np.mgrid[-8:9,-8:9]
    if show: print(np.round(s[3:14,3:14]).astype(int))
    g=lambda t,A,x0,y0,sg:(A*np.exp(-((xx-x0)**2+(yy-y0)**2)/2/sg**2)).ravel()
    try: q,_=curve_fit(g,0,s.ravel(),p0=(s.max(),0,0,1.5)); return round(abs(q[3])*2.355,2),round(q[0],1)
    except Exception as e: return None
print('source at 344.42932 -36.65963: fwhm px, height',fwhm(344.42932,-36.65963,True))
S=[p for p in k['P'] if 15<p['sn']<60]; print('other sources of S/N 15 to 60, fwhm px:',sorted([f[0] for f in (fwhm(p['ra'],p['dec']) for p in S[:60]) if f])[::4])
# 300 moved regions
from fit2 import region
q=[x for x in json.load(open(D+'out/predG.json')) if '190628' in x['image']][0]; r0,d0,sd,pa,cv=region(np.load(D+'out/cloudG2.npz')['X'],q['mjd'],'decam'); iv=np.linalg.inv(cv+np.eye(2)*.04)
C=[x for x in r['cands']]; print('absent-elsewhere sources on the whole chip in the old list (g 19.6-22.9):',len(C),'widths',sorted(round(x['width'],2) for x in C))
wd=[x for x in C if .6<x['width']<1.6]; print('of these with stellar width:',len(wd)); A=np.pi*5.99*np.sqrt(np.linalg.det(cv)); print('region area %.0f arcsec2, chip area %.0f; mean number by chance %.4f (any width), %.4f (stellar width)'%(A,2046*4094*.262**2,len(C)*A/(2046*4094*.262**2),len(wd)*A/(2046*4094*.262**2)))
