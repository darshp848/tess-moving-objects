from env import *
from search import followup as f
import requests,re
for n,ra,de,c in (('0215',217.0835,-30.4225,'c4d_1902'),('0227',216.5457,-30.5608,'c4d_1902'),('0715',207.1002,-28.4781,'c4d_1907'),('0814',206.8188,-28.1069,'c4d_1908')):
    for dx in ((-.1,0,.1) if n in('0215','0814') else (-.05,.05)):
      for lay in ('ls-dr10',):
        try: L=f.legacy_at(ra+dx,de,lay)
        except Exception as e: L=str(e)[:80]
        print(n,dx,lay,len(L),[x for x in L if c in x[1]][:6] if isinstance(L,list) else L)
