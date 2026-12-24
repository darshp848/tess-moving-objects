import sys,re,time,json,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects/tools/archive'); import eph,smoka
from astropy.time import Time; from astropy.coordinates import SkyCoord; import astropy.units as u
o=json.load(open(eph.ROOT+'/results/archive/peak3_orbit.json')); f=eph.integrate([o['state']],o['epoch'],2451000,2461500)
al=[]
for y in range(2014,2027):
    ra,de=eph.sky(f,[Time(f'{y}-01-01').jd+k*10 for k in range(37)],'T09'); 
    r=smoka.ask(round(ra.min()-1.2,2),round(ra.max()+1.2,2),round(de.min()-1.1,2),round(de.max()+1.1,2),f'{y}-01-01..{y}-12-31'); t=r.text; open(f'smoka_{y}.txt','w').write(t); L=[l for l in t.split('\n') if l.startswith('HSCA')]; print(y,len(L)); 
    if not L: print(re.sub(r'<[^>]*>|\s+',' ',t)[-600:])
    al+=L; time.sleep(1)
open('smoka_all.txt','w').write('\n'.join(al)); 
for l in al:
    m=re.match(r'(\S+)\s+(\S+)\s+OBJECT\s+(.*?)\s+(\S+)\s+(\d+:\d+:[\d.]+)\s+([+-]\d+:\d+:[\d.]+)\s+(\d+:\d+:[\d.]+)\s+([\d.]+)\s+(\S+)\s+(\S+)\s+(\S+)',l)
    if not m: print('??',l); continue
    c=SkyCoord(m[5],m[6],unit=('hourangle','deg')); j=Time(m[2]+'T'+m[7]).jd+float(m[8])/2/86400; a,b=eph.sky(f,[j],'T09'); s=c.separation(SkyCoord(a[0,0],b[0,0],unit='deg')).deg
    if s<1.0: print(m[1],m[2],m[7],m[8],m[4],m[3],'%.4f %+.4f'%(c.ra.deg,c.dec.deg),'pred %.5f %+.5f'%(a[0,0],b[0,0]),'sep %.3f'%s,m[10],m[11],m[9])
