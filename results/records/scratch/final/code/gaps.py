# where does the predicted place fall relative to the chips of the images not used?
import json,re,requests,numpy as np,sys; from tap import tap; from matplotlib.path import Path
H={'User-Agent':'python-astro-client/1.0'}
W={'210325_061841':(200.015325,22.546686),'230509_015805':(201.849096,21.574721),'250601_032153':(204.161341,20.273441),'250716_002326':(203.907141,19.856974),'170329_050743':(194.478937,24.828013),'180213_075320':(196.564367,23.791090),'160229_070500':(193.636634,25.060678),'150411_040219':(191.482436,25.938527)}
# chip layout from one good exposure (1285454 has few?), use 721226
L=tap("SELECT expnum,ccdname,ra_bore,dec_bore,ra0,dec0,ra1,dec1,ra2,dec2,ra3,dec3 FROM ls_dr11.ccds_annotated WHERE expnum=721226",t=60); print('layout chips',len(L))
lay={}
for l in L:
    rb,db=float(l['ra_bore']),float(l['dec_bore']); lay[l['ccdname']]=np.array([[ (float(l[f'ra{i}'])-rb)*np.cos(np.radians(float(l[f'dec{i}']))),float(l[f'dec{i}'])-db] for i in range(4)])
json.dump({k:v.tolist() for k,v in lay.items()},open('../dat/layout.json','w'))
def place(rb,db,ra,de):
    q=np.array([(ra-rb)*np.cos(np.radians(de)),de-db]); o=[]
    for n,v in lay.items():
        p=(v-q)*3600; on=Path(p).contains_point((0,0)); m=min(np.hypot(*(a+np.clip(-(a@(b-a))/((b-a)@(b-a)),0,1)*(b-a))) for a,b in zip(p,np.roll(p,-1,0))); o.append((not on,m if not on else -m,n))
    return min(o)
for lo,hi in ((60073.0,60073.2),(59298.2,59298.3)):
    q=tap(f"SELECT expnum,ccdname,ra_bore,dec_bore,filter,exptime,mjd_obs,psfdepth,ra0,dec0,ra1,dec1,ra2,dec2,ra3,dec3 FROM ls_dr11.ccds_annotated WHERE mjd_obs BETWEEN {lo} AND {hi} AND ra BETWEEN 197 AND 206 AND dec BETWEEN 19 AND 25",t=60); print(lo,len(q),q[:1])
# viewer DR10 list for the 2021-03-25 exposure: find chips over a grid round the place
seen={}
for dx in np.arange(-1,1.01,.5):
    for dy in np.arange(-1,1.01,.5):
        ra,de=200.015325+dx/.92,22.546686+dy
        t=requests.get('https://www.legacysurvey.org/viewer/exposures/',params=dict(ra=f'{ra:.5f}',dec=f'{de:.5f}',layer='ls-dr10'),headers=H,timeout=60).text
        for m in re.finditer(r'ccd/ls-dr10/(decam-(\d+)-(\w+))\.xhtml[^"]*">decam (\w) \d+ \w+</a>, ([\d.]+) sec \(x,y ~ (\d+),(\d+)\).*?(c4d_\d{6}_\d{6})',t,re.S):
            if '210325' in m.group(8): seen[m.group(1)]=(round(ra,3),round(de,3),m.group(6),m.group(7),m.group(8))
print(seen)
