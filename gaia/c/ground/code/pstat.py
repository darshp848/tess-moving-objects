import numpy as np
from eph import *
z=np.load('../pointings.npz'); c=z['cnt']; codes=list(z['codes'])
de,ra=np.meshgrid(np.arange(-89.5,90),np.arange(.5,360),indexing='ij'); b=abs(gal_b(ra,de)); l=gal_l(ra,de); w=np.cos(np.radians(de))
sl=np.sin(np.radians(de))*np.cos(EPS)-np.cos(np.radians(de))*np.sin(EPS)*np.sin(np.radians(ra)); beta=abs(np.degrees(np.arcsin(sl)))
deep=[codes.index(x) for x in 'G96 F51 F52 691 V00'.split()]
D=c[deep][:,:,2].sum(0).astype(float)  # stated limit>=20.0 ,years
D21=c[deep][:,:,4].sum(0).astype(float)
def row(n,m):
    ww=w*m; f=lambda x:(x*ww).sum()/ww.sum()
    print(f"{n:34s} area {ww.sum():6.0f}  G96+PS nights/yr(lim>=21): 2010-13 {f(D21[0:4].mean(0)):5.1f} 2014-20 {f(D21[4:11].mean(0)):5.1f} 2021-26 {f(D21[11:].mean(0)):5.1f} | frac sky with <3 nights in a year, median over 2014-26 {f(np.median(D21[4:],0)<3):.2f} | zero in all yrs {f(D21.sum(0)==0):.2f} | ATLAS/703 lim>=19.5 n/yr 2022-26 {f(c[[codes.index(x) for x in '703 T05 T08 M22 W68 R17'.split()]][:,12:,1].sum(0).mean(0)):5.1f}")
E=beta<30
print('|ecl lat|<30');
for lo,hi in [(0,5),(5,10),(10,15),(15,20),(20,30),(30,90)]:
    row(f'|b| {lo}-{hi} dec>-30',(b>=lo)&(b<hi)&(de>-30)&E)
print('centre side')
for lo,hi in [(0,5),(5,10),(10,15),(15,25)]:
    row(f'|b| {lo}-{hi} l<60|>300 dec>-30',(b>=lo)&(b<hi)&(de>-30)&E&((l<60)|(l>300)))
    row(f'|b| {lo}-{hi} l 120-240 ',(b>=lo)&(b<hi)&(de>-30)&E&((l>120)&(l<240)))
for lo,hi in [(-90,-60),(-60,-50),(-50,-40),(-40,-30),(-30,-20),(-20,0),(0,30),(30,60),(60,90)]:
    row(f'dec {lo}..{hi} |b|>15',(de>=lo)&(de<hi)&(b>15))
    row(f'dec {lo}..{hi} |b|<15',(de>=lo)&(de<hi)&(b<15))
