"""Pick asteroids for each exposure by calculation only (Horizons), before any pixel is read. Rules in README."""
import json,os,re,time,requests,numpy as np
from concurrent.futures import ThreadPoolExecutor
s=requests.Session(); s.headers['User-Agent']='astro-research-client/1.0'; C=np.load('ccds.npy'); USED=set(open('used_ast.txt').read().split()); URL='https://ssd.jpl.nasa.gov/api/horizons.api'
def hz(num,jd):
    p=dict(format='text',COMMAND=f"'{num};'",OBJ_DATA='NO',MAKE_EPHEM='YES',EPHEM_TYPE='OBSERVER',CENTER="'W84@399'",TLIST=f"'{jd:.9f}'",TLIST_TYPE='JD',TIME_TYPE='UT',QUANTITIES="'1,3,9,36'",CSV_FORMAT='YES',ANG_FORMAT='DEG',EXTRA_PREC='YES',SKIP_DAYLT='NO')
    for k in range(4):
        try:
            r=s.get(URL,params=p,timeout=60)
            if r.status_code==200 and '$$SOE' in r.text:
                L=r.text.split('$$SOE')[1].split('$$EOE')[0].strip().split(','); g=lambda v:float(v) if v.strip() not in('','n.a.') else None
                h=r.text.split('$$SOE')[0]; i=[k for k,c in enumerate(h.strip().split('\n')[-2].split(','))]
                return dict(ra=float(L[3]),dec=float(L[4]),rra=float(L[5]),rde=float(L[6]),V=g(L[7]),s3ra=g(L[9]),s3de=g(L[10]))
        except Exception as x: pass
        time.sleep(5*(k+1))
    return None
def one(e):
    fn=f"hz/{e['exp']}.json"
    if os.path.exists(fn) or not os.path.exists(f"id/{e['exp']}.json"): return e['exp'],'skip'
    J=json.load(open(f"id/{e['exp']}.json")); c=C[(C['expnum']==e['exp'])&(C['ccd_cuts']==0)]; rng=np.random.default_rng(e['exp']); jd=2400000.5+e['mjdobs']+(e['ex']+1.05)/2/86400; got=[]; n=0; why={}
    rows=[r for r in J['rows']]; rng.shuffle(rows)
    def hms(v): 
        q=re.split('[ :]+',v.strip()); return q
    pool=[]
    for r in rows:
        num=re.match(r'\s*\(?(\d+)',r[0]); V=float(r[6]) if r[6] not in('','n.a.') else None
        if not num or num[1] in USED or V is None or not 20.9<V<23.: continue
        h=re.findall(r'[\d.]+',r[1]); d=re.findall(r'[\d.]+',r[2]); ra=15*(float(h[0])+float(h[1])/60+float(h[2])/3600); de=(float(d[0])+float(d[1])/60+float(d[2])/3600)*(-1 if '-' in r[2] else 1)
        x=(ra-c['ra']+180)%360-180; x*=np.cos(np.radians(de)); y=de-c['dec']; k=np.where((abs(x)<.142)&(abs(y)<.067))[0]
        if len(k): pool.append((num[1],V,c['ccdname'][k[0]].decode().strip(),r[0].strip()))
    for hi in (0,1):
        m=0; t=0
        for num,V,ccd,nm in pool:
            if (V>=22)!=bool(hi) or m>=2 or t>=8: continue
            t+=1; q=hz(num,jd); n+=1
            if q is None or q['s3ra'] is None: why['no answer']=why.get('no answer',0)+1; continue
            x=((q['ra']-c['ra']+180)%360-180)*np.cos(np.radians(q['dec'])); y=q['dec']-c['dec']; k=np.where((abs(x)<.145)&(abs(y)<.070))[0]
            if not len(k): why['off chip']=why.get('off chip',0)+1; continue
            ccd=c['ccdname'][k[0]].decode().strip()
            rate=np.hypot(q['rra'],q['rde']); trail=rate*e['ex']/3600
            if max(q['s3ra'],q['s3de'])>.15: why['orbit']=why.get('orbit',0)+1; continue
            if trail>.4*e['fwhm']: why['trail']=why.get('trail',0)+1; continue
            m+=1; got.append(dict(num=num,name=nm,exp=e['exp'],ccd=ccd,band=e['band'],ex=e['ex'],mjdmid=jd-2400000.5,trail=trail,fwhm_list=e['fwhm'],airmass=e['airmass'],elong=e['elong'],**q))
    json.dump(dict(pool=len(pool),asked=n,out=why,got=got),open(fn,'w'),indent=1); return e['exp'],e['band'],len(rows),len(pool),n,len(got),why
if __name__=='__main__':
    with ThreadPoolExecutor(2) as ex:
        for r in ex.map(one,json.load(open('exp.json'))): 
            if r[1]!='skip': print(time.strftime('%H:%M:%S'),*r,flush=True)
