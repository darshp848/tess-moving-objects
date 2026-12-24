"""Bright asteroids (V 17 to 20) on the chips already on disk, by calculation only."""
import json,glob,os,re,time,numpy as np,warnings; warnings.filterwarnings('ignore'); import choose,feed_ls
from astropy.io import fits; from astropy.wcs import WCS
E={e['exp']:e for e in json.load(open('exp36.json'))}; os.makedirs('hzb',exist_ok=True); why={}
for ex,e in E.items():
    fn=f'hzb/{ex}.json'
    if os.path.exists(fn): continue
    rows=json.load(open(f'id_bright/{ex}.json'))['rows']; got=[]; jd=2400000.5+e['mjdobs']+(e['ex']+1.05)/2/86400
    for f in sorted(glob.glob(f'img/decam-{ex}-*_image.fits')):
        ccd=f.split('-')[2].split('_')[0]; w=WCS(fits.getheader(f,1)); r0,d0=map(float,w.all_pix2world(1022.5,2046.5,0))
        for r in rows:
            h=[float(v) for v in re.findall(r'[\d.]+',r[1])]; d=[float(v) for v in re.findall(r'[\d.]+',r[2])]; ra=15*(h[0]+h[1]/60+h[2]/3600); de=(d[0]+d[1]/60+d[2]/3600)*(-1 if r[2].strip()[0]=='-' else 1)
            if abs((ra-r0+180)%360-180)*np.cos(np.radians(de))>.22 or abs(de-d0)>.12: continue
            num=re.match(r'\s*\(?(\d+)',r[0])[1]; q=choose.hz(num,jd)
            def no(k): why[k]=why.get(k,0)+1
            if q is None or q['s3ra'] is None: no('no answer'); continue
            x,y=map(float,w.all_world2pix(q['ra'],q['dec'],0,quiet=True)); edge=min(x,y,2045-x,4093-y)
            if not edge>=60: no('off chip or edge'); continue
            if not 17<=q['V']<=20: no('V'); continue
            if max(q['s3ra'],q['s3de'])>=.06: no('orbit'); continue
            trail=np.hypot(q['rra'],q['rde'])*e['ex']/3600
            if trail>.4*e['fwhm']: no('trail'); continue
            a=dict(num=num,name=r[0],exp=ex,ccd=ccd,band=e['band'],ex=e['ex'],mjdmid=jd-2400000.5,trail=trail,fwhm_list=e['fwhm'],airmass=e['airmass'],elong=e['elong'],px=x,py=y,edge=edge,**q); a['ls']=feed_ls.ls(a); got.append(a)
    json.dump(dict(got=got),open(fn,'w'),indent=1); print(ex,e['band'],len(got),why,flush=True)
with open('listb.csv','w') as f:
    f.write('id,image,ra,dec,band\n'); n=0
    for p in sorted(glob.glob('hzb/*.json')):
        for a in json.load(open(p))['got']: f.write('%s_%s,%s-%s,%.4f,%.4f,%s\n'%(a['num'],a['exp'],a['exp'],a['ccd'],a['ra'],a['dec'],a['band'])); n+=1
print('DONE',n)
