import sys,pickle,numpy as np,requests,csv,io,json,time; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import orbit,known
S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
h,P=pickle.load(open(S+'p3.pkl','rb')); T0=2457000+P['t0']; O=orbit.Orbits(P['bary'],P['jd'],T0-60,T0+60); out={}
for d in range(-45,46,10):
    jd=T0+d; ra,de=known.unit2sky(O.seen(jd,known.eph()[0,3].compute(jd)/known.AU)[0]); ra,de=np.median(ra),np.median(de)
    for i in range(10):
        try:
            r=requests.get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci',params=dict(POS=f'{ra:.5f},{de:.5f}',ct='csv'),timeout=(10,60))
            if r.ok and 'obsjd' in r.text: break
        except requests.RequestException: pass
        time.sleep(2)
    else: print('failed',d); continue
    n=0
    for x in csv.DictReader(io.StringIO(r.text)):
        j=float(x['obsjd'])
        if abs(j-jd)<=5.01 and int(x['infobits'])<33554432:
            im=f"ztf_{x['filefracday']}_{int(x['field']):06d}_{x['filtercode']}_c{int(x['ccdid']):02d}_o_q{x['qid']}_sciimg.fits"; out[im]=dict(archive='ztf',image=im,mjd=j-2400000.5,filt=x['filtercode'],exptime=float(x['exptime']),maglim=float(x['maglimit']),ra=0.,dec=0.); n+=1
    print(d,round(ra,3),round(de,3),n,flush=True)
json.dump(sorted(out.values(),key=lambda r:r['mjd']),open(S+'p3_ztf.json','w')); print(len(out))
