"""Fetch the DECam CCDs (image and quality mask) that hold the predicted places; also other-night exposures there. Prints header facts only."""
import sys,re,gzip,json,numpy as np,requests; sys.path[:0]=['/home/user/tess-moving-objects/tools/b']
import archives as A
from pathlib import Path
D=Path('/home/user/data/fu/s0011_1_2_fast_224_1538/dec')
def ccds(ra,de,lay='ls-dr10'):
    t=A.get('https://www.legacysurvey.org/viewer/exposures/',dict(ra=f'{ra:.5f}',dec=f'{de:.5f}',layer=lay)).text
    return [dict(ccd=a,filt=b,exp=float(c),x=int(x),y=int(y),ref=r,mjd=float(m)) for a,b,c,x,y,r,m in re.findall(r'/viewer/ccd/%s/([\w-]+)\.xhtml[^>]*>decam (\w+) [^<]*</a>, ([\d.]+) sec \(x,y ~ (-?\d+),(-?\d+)\).*?(c4d_\d{6}_\d{6}).*?MJD ([\d.]+)'%re.escape(lay),t,re.S)]
def fetch(ccd,lay='ls-dr10'):
    out=[]
    for kind in ('image','dq'):
        f=D/f'{ccd}_{kind}.fits'
        if not f.exists():
            b=A.get(f'https://www.legacysurvey.org/viewer/{kind}-data/{lay}/{ccd}',timeout=120).content; f.write_bytes(gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b)
        out.append(f)
    return out
if __name__=='__main__':
    P={'c4d_190427_010314':(219.03514,-37.53820),'c4d_190427_062432':(219.00771,-37.53573),'c4d_190427_063350':(219.00692,-37.53565),'c4d_190427_064909':(219.00561,-37.53552)}; J={}
    for k,(ra,de) in P.items():
        c=ccds(ra,de); print(k,'exposures at the place',[(q['ref'],q['filt'],q['exp'],q['ccd'],q['x'],q['y']) for q in c],flush=True); J[k]=c
    json.dump(J,open(D/'ccds.json','w'),indent=0)
