import sys,re,time,json,numpy as np; sys.path[:0]=['/home/user/tess-moving-objects/tools/archive','/tmp/claude-0/s/710951617327/scratchpad/p3']; import eph,smoka
from astropy.time import Time; from astropy.coordinates import SkyCoord; import astropy.units as u
nm=sys.argv[1]; o=json.load(open(eph.ROOT+'/results/archive/'+dict(s17='s17_orbit8.json',p4='peak4_orbit3.json')[nm])); f=eph.integrate([o['state']],o['epoch'],2451000,2461500)
for y in range(2014,2027):
    ra,de=eph.sky(f,[Time(f'{y}-01-01').jd+k*10 for k in range(37)],'T09'); ra=np.degrees(np.unwrap(np.radians(ra[0]))); lo,hi=ra.min()-1.2,ra.max()+1.2; R=[(lo,hi)] if hi<=360 and lo>=0 else [(lo%360,360.),(0.,hi%360)]; n=k=0
    for a0,a1 in R:
        t=smoka.ask(round(a0,2),round(a1,2),round(de.min()-1.1,2),round(de.max()+1.1,2),f'{y}-01-01..{y}-12-31').text; L=[l for l in t.split('\n') if l.startswith('HSCA')]; n+=len(L)
        for l in L:
            m=re.match(r'(\S+)\s+(\S+)\s+OBJECT\s+(.*?)\s+(\S+)\s+(\d+:\d+:[\d.]+)\s+([+-]\d+:\d+:[\d.]+)\s+(\d+:\d+:[\d.]+)\s+([\d.]+)\s+(\S+)\s+(\S+)\s+(\S+)',l)
            if not m: continue
            c=SkyCoord(m[5],m[6],unit=('hourangle','deg')); j=Time(m[2]+'T'+m[7]).jd+float(m[8])/2/86400; a,b=eph.sky(f,[j],'T09'); s=c.separation(SkyCoord(a[0,0],b[0,0],unit='deg')).deg
            if s<.85: k+=1; print('  ',m[1],m[2],m[7],m[8]+' s',m[4],m[3],'distance %.3f deg'%s,flush=True)
        time.sleep(1)
    print(nm,y,'frames in the box',n,'near the place',k,flush=True)
