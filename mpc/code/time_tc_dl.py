import sys,os,gzip,requests,time
from concurrent.futures import ThreadPoolExecutor
D=os.path.dirname(os.path.abspath(__file__)); S=os.path.dirname(D)
s=requests.Session(); s.headers['User-Agent']='astro-research-client/1.0'; os.makedirs(D+'/x',exist_ok=True)
def dl(layer,c):
  for fn in (f'{S}/img/{c}.image.fits',f'{D}/x/{c}.image.fits'):
    if os.path.exists(fn): return fn
  for y in (layer,'ls-dr10','ls-dr11'):
    for k in range(3):
      try:
        r=s.get(f'https://www.legacysurvey.org/viewer/image-data/{y}/{c}',timeout=90)
        if r.status_code==200 and len(r.content)>5000:
          b=r.content; b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b
          if b[:6]==b'SIMPLE':
            open(fn+'.p','wb').write(b); os.rename(fn+'.p',fn); return fn
        if r.status_code!=503: break
      except Exception as e: pass
      time.sleep(6)
  return None
