"""Lead's last check of the files of each object: json against psv, against code 2, residuals, number of nights, ADES schema (official tools, offline), words that must not appear."""
import json,re,os,sys,subprocess,tempfile,glob; R=os.path.dirname(os.path.abspath(__file__))+'/../'
import ades; from lxml import etree; X=os.path.dirname(ades._version.__file__ if hasattr(ades,'_version') else list(ades.__path__)[0]+'/x')+'/data/xsd/submit.xsd'
def valid(t):
    d=tempfile.mkdtemp(); open(d+'/a.psv','w').write(t); subprocess.run([sys.executable,'-m','ades.psvtoxml',d+'/a.psv',d+'/a.xml'],capture_output=True,text=True)
    if not os.path.exists(d+'/a.xml') or not os.path.getsize(d+'/a.xml'): return 'not converted'
    s=etree.XMLSchema(etree.parse(X)); return 'VALID' if s.validate(etree.parse(d+'/a.xml')) else 'NOT VALID '+str(s.error_log[0].message)[:150]
for k in sys.argv[1:] or ('A5','A11','A24'):
    if not os.path.exists(R+k+'.json'): print(k,'no json'); continue
    J=json.load(open(R+k+'.json')); P=J['positions']; C={p['image']:p for p in json.load(open(R+f'code2/{k}.json'))['positions']}; import math; bad=[]; rows={}
    print('==',k,J['trkSub'],len(P),'positions',len({p['utc_mid'][:10] for p in P}),'nights, excluded',len(J['excluded']),'orbit',str(J['orbit'])[:420])
    need='image stn utc_mid ra_deg dec_deg rms_ra rms_dec sn mag mag_err band exptime_s program expnum n_gaia code2_dra code2_ddec res_ra res_dec'.split()
    for f in glob.glob(R+k+'_*.psv'):
        t=open(f).read(); h=None
        for l in t.splitlines():
            if l[:1] in '#!': continue
            v=l.split('|')
            if h is None: h=v; continue
            d=dict(zip(h,v)); rows[d['obsSubID']]=d
        print('  ',os.path.basename(f),valid(t),'| broken copy:',valid(re.sub(r'\|(\d+)\.(\d{7})\|',r'|7\1.\2|',t))[:60],'| submitter' ,re.findall('! name (.*)',t))
        bad+=[(os.path.basename(f),l) for l in t.splitlines() if len(l)>102 and l[:1]=='!']
    m=[0,0];s=0
    for p in P:
        bad+=[(p['image'],'missing field',n) for n in need if n not in p]; c=C.get(p['image'])
        q=rows.get(p['image']) or next((r for i,r in rows.items() if p['image'] in i or i in p['image']),None)
        if q is None: bad.append((p['image'],'not in psv'))
        elif abs(float(q['ra'])-p['ra_deg'])>1e-7 or abs(float(q['dec'])-p['dec_deg'])>1e-7 or q['obsTime'].rstrip('Z')!=p['utc_mid'].rstrip('Z') or abs(float(q['rmsRA'])-p['rms_ra'])>6e-4: bad.append((p['image'],'psv differs',q['ra'],p['ra_deg'],q['obsTime'],p['utc_mid']))
        if c is None: bad.append((p['image'],'no code 2')); continue
        a=(c['ra_deg']-p['ra_deg'])*3600*math.cos(math.radians(p['dec_deg'])),(c['dec_deg']-p['dec_deg'])*3600; big=max(map(abs,a)); fl=''
        if p['code2_dra'] is None or abs(a[0]-p['code2_dra'])>.002 or abs(a[1]-p['code2_ddec'])>.002: fl+=' FILE SAYS %s %s'%(p['code2_dra'],p['code2_ddec'])
        if big>.1 or abs(a[0])>2*p['rms_ra'] or abs(a[1])>2*p['rms_dec']: fl+=' OVER THE RULE'
        if c['utc_mid'].rstrip('Z')[:22]!=p['utc_mid'].rstrip('Z')[:22]: fl+=' TIME %s %s'%(c['utc_mid'],p['utc_mid'])
        m=max(m,[big,p['image']]) if m[0] else [big,p['image']]; s+=p['res_ra']**2+p['res_dec']**2
        print('    %s %s S/N %.1f err %.3f %.3f code2-code1 %+.3f %+.3f res %+.3f %+.3f mag %s gaia %s%s'%(p['image'],p['band'],p['sn'],p['rms_ra'],p['rms_dec'],*a,p['res_ra'],p['res_dec'],p['mag'],p['n_gaia'],fl))
    print('   largest code difference %.3f in %s; rms per axis %.3f'%(m[0],m[1],math.sqrt(s/2/len(P)))); print('   problems:',bad or 'none')
    for f in glob.glob(R+k+'*'):
        if f.endswith(('.md','.psv','.json')):
            t=open(f).read(); w=re.findall(r'\b(new|discover\w*|first|gmail|@\w+)\b',t,re.I); print('  ',os.path.basename(f),len(t.splitlines()),'lines; words to look at:',w)
