import requests, time, astropy
u='https://ps1images.stsci.edu/rings.v3.skycell/2101/088/rings.v3.skycell.2101.088.stk.r.unconv.fits'
r=requests.get(u,headers={'Range':'bytes=0-20159'},timeout=30); print(r.status_code,r.headers.get('Content-Range'),r.headers.get('Accept-Ranges'))
try:
    import fsspec, aiohttp; print('fsspec',fsspec.__version__)
except Exception as e: print(e)
