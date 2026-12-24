"""Own ZTF image list from IRSA along the peak 4 track (final orbit in peak4_orbit.json, used only to say where to look).
For each step of 6 days: all images holding the place. Kept: 'on' = image taken within 3.01 d of that date;
'yr-1','yr+1' = image taken 365.25 d earlier / later than the date whose place is queried (same sky, other time)."""
import json, csv, io, time, numpy as np, requests, eph
from concurrent.futures import ThreadPoolExecutor
W='/home/user/work-r/peak2/'
J=json.load(open('orbit_theirs.json')); O=eph.Orbit(J['barycentric_icrf_state_au_auday'],J['epoch_jd_tdb'],2458100,2461600)
D=np.arange(2458200.5,2461400,5.); tdb,o=eph.observer(D); ra,de,_=O.seen(tdb,o)
sun=eph.body(10,tdb).T-o; u=np.c_[np.cos(np.radians(de))*np.cos(np.radians(ra)),np.cos(np.radians(de))*np.sin(np.radians(ra)),np.sin(np.radians(de))]
el=np.degrees(np.arccos((u*sun).sum(1)/np.linalg.norm(sun,axis=1))); S=requests.Session(); S.headers['User-Agent']='astro-research-client/1.0'
def one(i):
    if el[i]<40: return i,[]
    for k in range(6):
        try:
            r=S.get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci',params=dict(POS=f'{ra[i]:.5f},{de[i]:.5f}',ct='csv'),timeout=(10,90))
            if r.ok and 'obsjd' in r.text: return i,list(csv.DictReader(io.StringIO(r.text)))
        except requests.RequestException: pass
        time.sleep(3+3*k)
    return i,None
out={}; bad=[]
with ThreadPoolExecutor(5) as ex:
    for n,(i,L) in enumerate(ex.map(one,range(len(D)))):
        if L is None: bad.append(float(D[i])); continue
        for x in L:
            t=float(x['obsjd'])
            for lab,sh in (('on',0.),('yr-1',-365.25),('yr+1',365.25)):
                if abs(t-sh-D[i])<=2.51 and (lab!='on' or el[i]>40):
                    nm=f"ztf_{x['filefracday']}_{int(x['field']):06d}_{x['filtercode']}_c{int(x['ccdid']):02d}_{x['imgtypecode']}_q{x['qid']}"
                    out[lab+':'+nm]=dict(set=lab,name=nm,obsjd=t,exptime=float(x['exptime']),filt=x['filtercode'],maglim=float(x['maglimit']),seeing=float(x['seeing']),infobits=int(x['infobits']),field=int(x['field']),ccd=int(x['ccdid']),qid=int(x['qid']),airmass=float(x['airmass']))
        if n%25==0: print(time.strftime('%H:%M:%S'),n,len(D),len(out),flush=True); json.dump(list(out.values()),open(W+'list.json','w'))
json.dump(list(out.values()),open(W+'list.json','w')); open(W+'list.done','w').write('x'); print('done',len(out),'no answer for dates',bad)
