"""Legacy Surveys viewer: DECam CCD list at the predicted places. No pixels. viewlist.py CLOUD MJD..."""
import sys,re,requests; from orb import *
X=np.load(sys.argv[1])['X'][:200]
for mj in map(float,sys.argv[2:]):
    r,d=sky(X,[mj]); r,d=np.median(r),np.median(d)
    for lay in ('ls-dr10',):
        t=requests.get('https://www.legacysurvey.org/viewer/exposures/',params=dict(ra=f'{r:.5f}',dec=f'{d:.5f}',layer=lay),timeout=(10,90),headers={'User-Agent':'python-requests'}).text
        L=sorted({b for a,b in re.findall(r'/viewer/ccd/ls-dr10/(decam-\d+-\w+)\.xhtml.*?(c4d_\d{6}_\d{6})',t)}); print(mj,round(r,4),round(d,4),lay,len(L),L)
