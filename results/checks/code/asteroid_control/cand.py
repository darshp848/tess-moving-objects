"""Step 1, no pixels: known asteroids near each exposure (SkyBoT), the chip each one falls on (Legacy Surveys viewer
exposure list, coordinates only) and the JPL Horizons place for W84. Usage: cand.py WORKDIR"""
import sys,json,re,time,requests,numpy as np; from concurrent.futures import ThreadPoolExecutor
W=sys.argv[1]; H={'User-Agent':'python-astro-client/1.0'}; OBS=json.load(open('/home/user/tess-moving-objects/results/followup/peak3_final.json'))['observations']
def get(u,p,n=4,t=60):
    for i in range(n):
        try: r=requests.get(u,params=p,headers=H,timeout=(15,t)); r.raise_for_status(); return r.text
        except Exception as e: err=repr(e)[:160]; time.sleep(3*(i+1))
    print('FAILED',u,err,flush=True); return ''
def sky(o):
    t=get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php',{'-ep':'%.8f'%(o['mjd_mid_utc']+2400000.5),'-ra':o['ra_deg'],'-dec':o['dec_deg'],'-rd':2.1,'-mime':'text','-output':'object','-loc':'W84','-filter':0,'-objFilter':100,'-from':'astro-client'},t=100); L=[]
    for l in t.splitlines():
        q=[x.strip() for x in l.split('|')]
        if l.startswith('#') or len(q)<8: continue
        h=[float(x) for x in q[2].split()]; s=-1 if q[3][0]=='-' else 1; d=[abs(float(x)) for x in q[3].split()]
        L.append(dict(num=q[0],name=q[1],ra=15*(h[0]+h[1]/60+h[2]/3600),dec=s*(d[0]+d[1]/60+d[2]/3600),cls=q[4],V=float(q[5]),err=float(q[6]),dist=float(q[7])))
    print(o['image'],'skybot all',len(L),'V 17-21.5 and SkyBoT err<1.5:',sum(17<=x['V']<=21.5 and x['err']<1.5 for x in L),flush=True); return [x for x in L if 17<=x['V']<=21.5 and x['err']<1.5]
def chip(a):
    o,x=a; l='ls-dr11' if o['image'].startswith('c4d_24') else 'ls-dr10'
    t=get('https://www.legacysurvey.org/viewer/exposures/',dict(ra='%.6f'%x['ra'],dec='%.6f'%x['dec'],layer=l)); m=re.search(r'decam-%d-(\w+)\.xhtml.*?\(x,y ~ (\d+),\s*(\d+)\)'%o['expnum'],t,re.S)
    if m: x.update(chip=m.group(1),x=int(m.group(2)),y=int(m.group(3)))
    return x
def hor(o,x,center='W84@399'):
    h=o['exptime_s']/86400/2; j=o['mjd_mid_utc']+2400000.5; c=x['num']+';' if x['num']!='-' else 'DES='+x['name']+';'
    t=get('https://ssd.jpl.nasa.gov/api/horizons.api',{'format':'text','COMMAND':"'%s'"%c,'OBJ_DATA':"'YES'",'MAKE_EPHEM':"'YES'",'EPHEM_TYPE':"'OBSERVER'",'CENTER':"'%s'"%center,'TLIST':"'%s'"%' '.join('%.8f'%q for q in (j-h,j,j+h)),'TLIST_TYPE':"'JD'",'TIME_TYPE':"'UT'",'QUANTITIES':"'1,9,20,36'",'ANG_FORMAT':"'DEG'",'EXTRA_PREC':"'YES'",'CSV_FORMAT':"'YES'",'REF_SYSTEM':"'ICRF'"})
    if '$$SOE' not in t: print('no ephemeris',x['num'],x['name'],t[-300:]); return None
    R=[[q.strip() for q in l.split(',')] for l in t.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()]; hd=[q.strip() for q in t.split('$$SOE')[0].strip().splitlines()[-2].split(',')]
    i={k:n for n,k in enumerate(hd)}; a=[k for k in hd if k.startswith('R.A.')][0]; d=[k for k in hd if k.startswith('DEC_') and '3sig' not in k][0]; e1=[k for k in hd if k.startswith('RA_3')][0]; e2=[k for k in hd if k.startswith('DEC_3')][0]
    arc=re.search(r'data arc[^:]*:\s*([^\n]+)|# obs[^\n]*?\((\d{4}[^)]*)\)',t,re.I); f=lambda r,k: float(r[i[k]])
    n=re.search(r'Target body name:\s*(.+?)\s{2,}',t); return dict(ra=[f(r,a) for r in R],dec=[f(r,d) for r in R],V=R[1][i['APmag']],delta=f(R[1],'delta'),s3=(f(R[1],e1),f(R[1],e2)),arc=(arc.group(1) or arc.group(2)) if arc else None,target=n.group(1) if n else None)
if __name__=='__main__':
    with ThreadPoolExecutor(3) as ex: S=list(ex.map(sky,OBS))
    J=[(o,x) for o,s in zip(OBS,S) for x in s]
    with ThreadPoolExecutor(4) as ex: list(ex.map(chip,J))
    J=[(o,x) for o,x in J if 'chip' in x]; print('on chips',len(J),flush=True)
    def one(a):
        o,x=a; x['jpl']=hor(o,x); x['geo']=hor(o,x,'500@399'); return x
    with ThreadPoolExecutor(4) as ex: list(ex.map(one,J))
    json.dump([dict(image=o['image'][4:],expnum=o['expnum'],own_chip=o['ccd'],filter=o['filter'],exptime=o['exptime_s'],mjd=o['mjd_mid_utc'],**x) for o,x in J],open(W+'/dat/cand.json','w'),indent=1)
    for o,x in J:
        q=x['jpl']
        if q: c=np.cos(np.radians(q['dec'][1])); r=np.hypot((q['ra'][2]-q['ra'][0])*c,q['dec'][2]-q['dec'][0])*3600/o['exptime_s']*3600; print(o['image'][4:],o['ccd'],'|',x['num'],x['name'],x['chip'],x['x'],x['y'],'V',q['V'],'%.1f"/h trail %.2f"'%(r,r*o['exptime_s']/3600),'3sig',q['s3'],q['arc'],q['target'])
