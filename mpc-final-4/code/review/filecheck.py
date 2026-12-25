import json,sys,math,gzip,re,html,requests,os,time
from astropy.io import fits
from astropy.time import Time
from concurrent.futures import ThreadPoolExecutor
S=sys.argv[1]
A={a['image']:a for a in json.load(open(S+'/wt/three-1/three/positions.json'))['A35']['positions']}
O={a['image']:a for a in json.load(open(S+'/wt/open-1/open/positions.json'))['A35']['positions']}
B1={m['name']:m for m in json.load(open(S+'/wt/open-1/open/second/measured.json'))['measurements'] if m.get('object')=='Q'}
B2={m['name'].replace('_ori',''):m for m in json.load(open(S+'/wt/three-1/three/second/measured.json'))}
P=[];h=None
for l in open('TMOA35.psv'):
    c=l.rstrip('\n').split('|')
    if c[0]=='permID': h=c
    elif h and l[0] not in '#!': P.append(dict(zip(h,c)))
out=[]
def get(u,**k):
    for i in range(3):
        try:
            r=requests.get(u,headers={'User-Agent':'generic-research-client/1.0'},timeout=25,**k)
            if r.status_code==200: return r
            e='HTTP %d'%r.status_code
        except Exception as x: e=repr(x)[:80]
        time.sleep(2)
    raise RuntimeError(e)
def hdr(p):
    i=p['obsSubID']; a=A[i]; r={}
    try:
        if p['stn']=='X11':
            t=html.unescape(get('https://archive.eso.org/hdr?DpId='+i).text)
            for k in ('DATE-OBS','EXPTIME','MJD-OBS','TELESCOP','INSTRUME','OBJECT'):
                m=re.search(r'^%s\s*=\s*\'?([^\'/\n]+)'%k,t,re.M); r[k]=m[1].strip() if m else None
            m=re.search(r'FILT1 NAME\s*=\s*\'([^\']+)',t); r['FILTER']=m[1] if m else None
            m=re.search(r'OBS PROG ID\s*=\s*\'([^\']+)',t); r['PROPID']=m[1] if m else None
        else:
            f='hdr/%s.fits'%i
            if not os.path.exists(f):
                if i=='c4d_160901_020914':
                    b=get('https://datalab.noirlab.edu/svc/cutout',params=dict(col='',siaRef=i+'_ori.fits.fz',extn=1,POS='%s,%s'%(a['ra_deg'],a['dec_deg']),SIZE='0.02,0.02')).content
                else:
                    b=get('https://www.legacysurvey.org/viewer/image-data/ls-dr11/decam-%s-%s'%(a['expnum'],a['chip'])).content
                open(f,'wb').write(gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b)
            for x in fits.open(f):
                for k in ('DATE-OBS','MJD-OBS','EXPTIME','FILTER','EXPNUM','PROPID','TIMESYS','OBSERVAT','INSTRUME','OBJECT','PROPOSER'):
                    if k in x.header: r.setdefault(k,str(x.header[k]).strip())
        m=Time(r['DATE-OBS'][:26],scale='utc').jd+float(r['EXPTIME'])/172800
        r['file_minus_header_mid_s']=round((Time(p['obsTime'].rstrip('Z'),scale='utc').jd-m)*86400,2)
        if r.get('MJD-OBS'): r['mid_from_MJD-OBS_minus_file_s']=round((float(r['MJD-OBS'])+2400000.5+float(r['EXPTIME'])/172800-Time(p['obsTime'].rstrip('Z'),scale='utc').jd)*86400,2)
    except Exception as x: r['error']=repr(x)[:150]
    return r
with ThreadPoolExecutor(3) as e: H=list(e.map(hdr,P))
for p,hd in zip(P,H):
    i=p['obsSubID']; a=A[i]; c=math.cos(math.radians(a['dec_deg'])); prob=[]
    if i in B1: b=B1[i]; b=dict(ra=b['ra'],dec=b['dec'],err=b['err_as'],sn=b['sn'],t=Time(b['mid_mjd_utc'],format='mjd',scale='utc').isot,src='open-1 second')
    else:
        m=B2.get(i) or next(v for k,v in B2.items() if k.startswith('decam-%s-'%a.get('expnum')) and k.endswith('-'+a['chip']))
        s=min(m['sources'],key=lambda s:math.hypot((s['ra']-a['ra_deg'])*c,s['dec']-a['dec_deg'])); b=dict(ra=s['ra'],dec=s['dec'],err=s['err_total_arcsec'],sn=s['sn'],t=m['utc_mid'],src='three-1 second',nsrc=len(m['sources']),dist=s.get('dist_from_place_arcsec'))
    de=(b['ra']-a['ra_deg'])*3600*c; dn=(b['dec']-a['dec_deg'])*3600
    if '%.7f'%b['ra']!=p['ra'] or '%+.7f'%b['dec']!=p['dec']: prob.append('place differs from second program')
    if '%.3f'%max(a['rms_ra'],b['err'][0])!=p['rmsRA'] or '%.3f'%max(a['rms_dec'],b['err'][1])!=p['rmsDec']: prob.append('error is not the larger one')
    if abs((Time(p['obsTime'].rstrip('Z')).jd-Time(a['utc_mid'].rstrip('Z')).jd)*86400)>0.002: prob.append('time differs from first program')
    if abs((Time(p['obsTime'].rstrip('Z')).jd-Time(b['t'].rstrip('Z')).jd)*86400)>1: prob.append('time differs from second program')
    if p['band'] and p['band']!='P'+a['band']: prob.append('band')
    if p['mag'] and '%.2f'%a['mag']!=p['mag']: prob.append('mag')
    if p['stn']!=a['stn']: prob.append('station')
    if '%.0f'%a['exptime_s']!=p['exp']: prob.append('exp')
    if hd.get('EXPTIME') and abs(float(hd['EXPTIME'])-float(p['exp']))>0.5: prob.append('exp vs header')
    if 'file_minus_header_mid_s' in hd and abs(hd['file_minus_header_mid_s'])>1: prob.append('time vs header')
    o=O.get(i)
    d=dict(image=i,file_time=p['obsTime'],sn1=a['sn'],sn2=b['sn'],second=b['src'],diff_e=round(de,3),diff_n=round(dn,3),err1=[a['rms_ra'],a['rms_dec']],err2=b['err'],in_open1=bool(o),
           open1_same=(o['ra_deg']==a['ra_deg'] and o['utc_mid']==a['utc_mid']) if o else None,width_ratio=a.get('width_ratio'),fwhm=a.get('fwhm'),step=a.get('step'),band1=a['band'],mag=a.get('mag'),header=hd,problems=prob)
    out.append(d); print(i,p['obsTime'],'sn',a['sn'],b['sn'],'diff',d['diff_e'],d['diff_n'],b['src'],'| hdr',{k:hd.get(k) for k in('DATE-OBS','EXPTIME','FILTER','PROPID','TIMESYS','OBJECT','PROPOSER','file_minus_header_mid_s','mid_from_MJD-OBS_minus_file_s','error') if hd.get(k) is not None},'| PROBLEMS',prob)
json.dump(out,open('filecheck.json','w'),indent=1)
