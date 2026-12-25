"""Rules 3 and 4 of RULES.md, and the file of all positions. python part2.py OLD.psv ADDED.psv compare.json SECOND.json headers.json ARCS.json MERGED.psv OUT.json   (SPLITS, SPLITS_CACHE as for run_splits.py; folder of run_splits.py in CODE)"""
import sys,os,json,math,re,hashlib,datetime as D,numpy as np
sys.path.insert(0,os.environ['CODE']);import run_splits as R;S=R.S
old,add,cf,sf,hf,af,mf,of=sys.argv[1:];T=lambda t:D.datetime.fromisoformat(t.rstrip('Z')[:26]);O=R.read(old);A=R.read(add);E=[];N=[];nm=O[0]['trkSub'];ob='A'+str(int(nm[4:]))
C={r['image']:r for r in json.load(open(cf)) if r['object']==ob};P={p['id']:p for p in json.load(open(sf))['places']};H={h['image']:h for h in json.load(open(hf)) if h['object']==ob};X={p['image']:p for p in json.load(open(af))[ob]['positions']};rows=[];used=set()
raw=open(add,'rb').read();txt=raw.decode('utf-8','replace');block=None;first=txt.split('\n')[0];col=None
if not txt.isascii(): E.append('not plain ASCII')
if first!='# version=2022': E.append('first line is not the ADES version')
for n,l in enumerate(txt.split('\n')[:-1] if txt.endswith('\n') else txt.split('\n')):
    if l.startswith('! mpcCode'): block=l.split()[2]
    elif l.startswith('permID') or l.startswith('trkSub'): col=l.split('|')
    elif l and l[0] not in '#!':
        c=l.split('|')
        if col is None or len(c)!=len(col): E.append(f'line {n+1}: {len(c)} columns');continue
        if dict(zip(col,c))['stn']!=block: E.append(f'line {n+1}: station not that of its block')
    if l.startswith('! line') and len(l)>87: N.append(f'line {n+1}: comment over 80 characters')
for q in A:
    t=T(q['obsTime']);m=[i for i,h in H.items() if abs((T(h['middle_utc'])-t).total_seconds())<30]
    r=dict(sub=q['obsSubID'],obsTime=q['obsTime'])
    if len(m)!=1: E.append(f"{q['obsSubID']}: {len(m)} images at this time");rows.append(r);continue
    i=m[0];c=C[i];r['image']=i
    if i in used: E.append(f'{i}: twice')
    used.add(i)
    if not c.get('accepted_by_numbers'): E.append(f'{i}: does not count by the rule');rows.append(r);continue
    p=P[c['id']];x=X[i];r['file_minus_header_s']=round((t-T(H[i]['middle_utc'])).total_seconds(),3)
    if abs(r['file_minus_header_s'])>1: E.append(f'{i}: time')
    for a,b in(('ra','ra_deg'),('dec','dec_deg')):
        k=len(q[a].split('.')[1]);r[a+'_file_minus_second_mas']=round((float(q[a])-p[b])*3.6e6,2)
        if k<6 or abs(float(q[a])-p[b])>.51*10**-k+1e-12: E.append(f'{i}: {a} {q[a]} but second-2 {p[b]}')
    for a,b,d in(('rmsRA','err_ra_arcsec','rms_ra'),('rmsDec','err_dec_arcsec','rms_dec')):
        w=max(p[b],x[d]);r[a]=[q[a],round(w,4)]
        if abs(float(q[a])-w)>.0051: E.append(f'{i}: {a} {q[a]} but the larger error is {w}')
    if q['stn']!=x['stn']: E.append(f'{i}: station {q["stn"]}')
    if q['trkSub']!=nm: E.append(f'{i}: trkSub {q["trkSub"]}')
    if q.get('mode')!='CCD' or q.get('astCat')!='Gaia3': E.append(f'{i}: mode or catalog')
    if q.get('mag'):
        r['mag']=[q['mag'],q.get('band'),p['mag'],x['mag'],x['band']]
        if min(abs(float(q['mag'])-p['mag']),abs(float(q['mag'])-x['mag']))>.0051: E.append(f'{i}: magnitude')
        if not(q.get('band') and q.get('rmsMag') and q.get('photCat')): E.append(f'{i}: magnitude without band, error or catalog')
        elif q['band'][-1]!=x['band'][-1]: N.append(f"{i}: band {q['band']}, image {x['band']}")
    if q.get('exp') and abs(float(q['exp'])-x['exptime_s'])>.51: E.append(f'{i}: exposure')
    if q.get('remarks') and x['expnum'] not in q['remarks']+q['obsSubID']: N.append(f'{i}: exposure number not in the line')
    if not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(\.\d+)?Z',q['obsTime']): E.append(f'{i}: form of the time')
    for o in O:
        if o['stn']==q['stn'] and abs((T(o['obsTime'])-t).total_seconds())<60 or (o['ra'],o['dec'])==(q['ra'],q['dec']) or x['expnum'] in o.get('remarks','') or o['obsSubID']==q['obsSubID']: E.append(f'{i}: was sent before')
    rows.append(r)
miss=[i for i,c in C.items() if c.get('accepted_by_numbers') and i not in used]
# rule 3
s=R.make(O);p,c0,cov=s.fit();t0=s.t0;B=R.make(A,t0=t0);F=B.F
J=np.zeros((B.n,2,6))
def pred(z): 
    u=S.model(z,s.F,s.o0,s.k0,B.jd,B.obs,S.PT,S.PP,S.MASS);return u
u0=pred(p);G=[]
for j in range(6):
    h=S.Obj.STEP[j];e=np.zeros(6);e[j]=h;G.append((pred(p+e)-pred(p-e))/2/h)
ok=True
for i,q in enumerate(A):
    ra,de=float(q['ra']),float(q['dec']);f=S.frame(ra,de);a,d=np.radians([ra,de]);v=np.array([np.cos(d)*np.cos(a),np.cos(d)*np.sin(a),np.sin(d)]);m=f[:2]@(v-u0[i])*S.AS;jj=np.array([f[:2]@g[i] for g in G]).T*S.AS;K=jj@cov@jj.T;e=np.sqrt(np.diag(K));w=np.hypot(e,[float(q['rmsRA']),float(q['rmsDec'])]);z=m/w;ok&=bool((abs(z)<=3.5).all());rows[i]['against_old_orbit']=dict(miss_E_N=[round(float(b),3) for b in m],prediction_error=[round(float(b),3) for b in e],in_combined_errors=[round(float(b),2) for b in z])
    full=K+np.diag([float(q['rmsRA'])**2,float(q['rmsDec'])**2]);rows[i]['against_old_orbit']['chi2_2d']=round(float(m@np.linalg.solve(full,m)),2)
h=[l for l in open(old).read().rstrip('\n').split('\n')];cols='permID|trkSub|obsSubID|mode|stn|obsTime|ra|dec|rmsRA|rmsDec|astCat|mag|rmsMag|band|photCat|exp|remarks'.split('|')
open(mf,'w').write('\n'.join(h)+'\n'+'\n'.join('|'.join(q.get(k,'') for k in cols) for q in A)+'\n')
json.dump(dict(object=nm,sha256=hashlib.sha256(raw).hexdigest(),old_positions=len(O),added=len(A),counting_but_not_in_file=miss,errors=E,notes=N,all_within_3p5_combined=ok,rows=rows),open(of,'w'),indent=1)
print(nm,hashlib.sha256(raw).hexdigest()[:16],len(O),'+',len(A),'errors',E,'notes',N,'missing',miss,'rule 3',ok)
for r in rows: print('  ',r.get('image'),r.get('file_minus_header_s'),r['against_old_orbit'])
