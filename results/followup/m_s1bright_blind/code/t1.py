from net import get
import time,gzip
t=time.time(); b=get('https://www.legacysurvey.org/viewer/image-data/ls-dr10/decam-675523-N10',timeout=120).content; print(len(b),time.time()-t)
open('t.fits','wb').write(gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b)
from astropy.io import fits; h=fits.open('t.fits'); h.info(); print(repr(h[-1].header))
