import sys,re,time,json,numpy as np,requests; sys.path.insert(0,'/home/user/tess-moving-objects/tools/archive'); import eph
from astropy.time import Time; from astropy.coordinates import SkyCoord
o=json.load(open(eph.ROOT+'/results/archive/peak3_orbit.json')); f=eph.integrate([o['state']],o['epoch'],2451000,2461500)
S=requests.Session(); S.headers['User-Agent']='generic-client/1.0'; h=S.get('https://smoka.nao.ac.jp/SUPsearch.jsp',timeout=60).text
sel=re.search(r'name="band".*?</select>',h,re.S)[0]; bands=[b.strip() for b in re.findall(r'<option[^>]*value=([^>]*)>',sel)]; print(len(bands))
dc=re.search(r'name="dispcol".*?</select>',h,re.S)[0]; print(re.findall(r'value="?([\w]+)',dc))
hid=re.findall(r'<input[^>]*type="hidden"[^>]*name="([^"]*)"[^>]*value="([^"]*)"',h); print(hid)
n=0
for y in range(1999,2018):
    ra,de=eph.sky(f,[Time(f'{y}-01-01').jd+k*10 for k in range(37)],'T09')
    d=[('object',''),('resolver','NONE'),('coordsys','Equatorial'),('equinox','J2000'),('fieldofview','auto'),('RadOrRec','rectangle'),('longitudeC',''),('latitudeC',''),('radius','10.0'),('longitudeF',f'{ra.min()-.5:.2f}'),('longitudeT',f'{ra.max()+.5:.2f}'),('latitudeF',f'{de.min()-.5:.2f}'),('latitudeT',f'{de.max()+.5:.2f}'),('date_obs',f'{y}-01-01..{y}-12-31'),('exptime',''),('observer',''),('prop_id',''),('frameid',''),('exp_id',''),('dataset',''),('asciitable','Ascii'),('frameorshot','Shot'),('action','Search'),('obs_mod','IMAG'),('data_typ','OBJECT'),('bandwidth_type','FILTER')]+[('band',b) for b in bands]+[('obs_cat','Science Observation'),('obs_cat','Engineering Observation'),('instruments','SUP'),('seeing','ALL'),('elongation','ALL'),('limitingMag','ALL'),('skyLevel','ALL'),('calib_typ','ALL')]+[('dispcol',c) for c in 'FRAMEID DATE_OBS OBJECT FILTER RA2000 DEC2000 UT_START EXPTIME EXP_ID'.split()]
    t=S.post('https://smoka.nao.ac.jp/SUPsearch',data=d,timeout=(15,120)).text; L=[l for l in t.split('\n') if l.startswith('SUP')]; k=0
    for l in L:
        m=re.match(r'(\S+)\s+(\S+)\s+(.*?)\s+(\S+)\s+(\d+:\d+:[\d.]+)\s+([+-]\d+:\d+:[\d.]+)\s+(\d+:\d+:[\d.]+)\s+([\d.]+)',l)
        if not m: continue
        c=SkyCoord(m[5],m[6],unit=('hourangle','deg')); a,b=eph.sky(f,[Time(m[2]+'T'+m[7]).jd],'T09'); s=np.hypot((c.ra.deg-a[0,0])*np.cos(np.radians(b[0,0])),c.dec.deg-b[0,0])
        if s<.4: print('HIT',l[:150],round(float(s),3)); k+=1
    print(y,len(L),k, '' if L else re.sub(r'<[^>]*>|\s+',' ',t)[-90:],flush=True)
