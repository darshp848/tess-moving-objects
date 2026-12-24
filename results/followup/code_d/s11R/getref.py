"""Other-night CCDs of the same places from the Legacy viewer, stored in the same naming."""
from getccd import *
from concurrent.futures import ThreadPoolExecutor
def go(a):
    c,ref=a
    try: i,q=fetch(c)
    except Exception as e: return ref,str(e)[:80]
    from astropy.io import fits
    H=[h for h in fits.open(i) if h.data is not None][-1]; Q=[h for h in fits.open(q) if h.data is not None][-1]; fits.PrimaryHDU(H.data,H.header).writeto(D/f'{ref}_ooi_{c[-3:]}.fits',overwrite=True); fits.PrimaryHDU(Q.data,Q.header).writeto(D/f'{ref}_ood_{c[-3:]}.fits',overwrite=True); i.unlink(); q.unlink(); return ref,H.data.shape,H.header.get('MAGZERO'),H.header.get('EXPTIME'),H.header.get('FILTER')
if __name__=='__main__':
    L=[a.split(':') for a in sys.argv[1:]]
    with ThreadPoolExecutor(3) as p:
        for r in p.map(go,L): print(*r,flush=True)
