"""CFHT cutouts from CADC (public, no login). cget.py OUTDIR RA DEC RADIUS_arcmin ID [ID ...]"""
import sys,os,time,requests; from concurrent.futures import ThreadPoolExecutor
O,ra,de,r=sys.argv[1],*map(float,sys.argv[2:5])
def one(i):
    fn=f'{O}/{i}.fits'
    if os.path.exists(fn) and os.path.getsize(fn)>3000: return i,os.path.getsize(fn),'have'
    e=''
    for k in range(4):
        try:
            q=requests.get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync',params=dict(ID=f'cadc:CFHT/{i}p.fits.fz',CIRCLE=f'{ra:.5f} {de:.5f} {r/60:.5f}'),timeout=(10,200))
            if q.ok: open(fn,'wb').write(q.content); return i,len(q.content),'ok'
            e=f'{q.status_code} {q.text[:120]}'
        except requests.RequestException as x: e=type(x).__name__
        time.sleep(3)
    return i,0,e
with ThreadPoolExecutor(3) as p:
    for v in p.map(one,sys.argv[5:]): print(*v,flush=True)
