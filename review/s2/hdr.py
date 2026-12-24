import requests, re, io, sys
from astropy.io import fits
B='https://stpubdata.s3.amazonaws.com/'
r=requests.get(B,params={'list-type':'2','prefix':'tess/public/ffi/s0002/2018/250/1-3/'},timeout=60).text
keys=re.findall('<Key>(.*?)</Key>',r); print(len(keys), keys[0])
raw=requests.get(B+keys[0],headers={'Range':'bytes=0-40319'},timeout=60).content
txt=raw.decode('ascii','replace')
cards=[txt[i:i+80] for i in range(0,len(txt),80)]
n_end=[i for i,c in enumerate(cards) if c.startswith('END ')]
print('END cards at', n_end, [ (i+1)*80 for i in n_end])
for c in cards:
    if re.match(r'(TSTART|TSTOP|BARYCORR|DATE-OBS|DATE-END|EXPOSURE|TIMEREF|TIMESYS|TASSIGN|BJDREF|NAXIS|BITPIX|SCC|SCIROW|CRPIX|CRVAL|A_ORDER|DQUALITY|TELAPSE|LIVETIME|INT_TIME|FRAMETIM|NUM_FRM|TIERRELA|TIMEDEL|TIMEPIXR|MIDTIME|XTENSION|EXTNAME|RA_|DEC_)',c): print(c.rstrip())
