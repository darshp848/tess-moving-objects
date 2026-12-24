"""Reviewer's known-object checks. python known.py NAME site  (uses NAME_state.npy). Read-only queries."""
import numpy as np, sys, json, gzip, re, os, glob, time, requests, warnings
sys.path.insert(0,'/home/user/review7'); import orb
from astropy.time import Time
warnings.filterwarnings('ignore')
SC='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
name=sys.argv[1]; S=np.load(name+'_state.npy'); t0,s=S[0],S[1:]; UA={'User-Agent':'research-script/1.0'}
P=orb.Prop(s,t0,2455200.,2461500.)
if '--nojpl' in sys.argv: sys.argv.remove('--nojpl')
def geo(jd):
    jd=np.atleast_1d(np.asarray(jd,float)); e=np.array([orb.earth(j) for j in jd]); return orb.radec(P,jd,e)
def sep(a1,d1,a2,d2):
    a1,d1,a2,d2=map(np.radians,(a1,d1,a2,d2)); return np.degrees(np.arccos(np.clip(np.sin(d1)*np.sin(d2)+np.cos(d1)*np.cos(d2)*np.cos(a1-a2),-1,1)))
H=orb.elements(s,t0); B=orb.elements(s,t0,False)
print('== A. elements. heliocentric at my epoch:',{k:round(float(v),4) for k,v in H.items()})
jh=2460000.5; st=np.r_[P(np.array([jh]))[0],(P(np.array([jh+0.5]))[0]-P(np.array([jh-0.5]))[0])]; BH=orb.elements(st,jh,False)
print('   barycentric at JD 2460000.5 (frame of Han et al. 2026):',{k:round(float(v),4) for k,v in BH.items()})
HAN=[('TNO-1',58.62,.365,21.93,37.25,37.6),('TNO-2',62.65,.451,16.40,34.39,56.9),('TNO-3',53.99,.311,27.13,37.20,39.7),('TNO-4',41.47,.018,22.71,40.71,42.2),('TNO-5',46.11,.317,24.30,31.50,31.6),('TNO-6',46.40,.165,26.31,38.74,42.5),('TNO-7',43.70,.114,22.74,38.72,40.5),('TNO-8',43.94,.099,25.90,39.58,42.2),('TNO-9',39.22,.239,16.70,29.83,31.2),('TNO-10',55.25,.303,27.23,38.49,46.6),('TNO-11',39.01,.364,21.64,24.81,25.0)]
CAND=[('Cand-1',18.6,34.6),('Cand-2',29.1,30.4),('Cand-3',21.2,26.6),('Cand-4',37.2,38.3),('Cand-5',24.0,36.9),('Cand-6',12.1,52.1),('Cand-7',15.5,31.3),('Cand-8',23.6,41.0)]
d=sorted((abs(BH['i']-h[3])/0.3+abs(BH['a']-h[1])/0.5+abs(BH['e']-h[2])/0.02,h[0],h[1:]) for h in HAN)[:2]
print('   nearest Han TNOs (score, name, a e i q r):',[(round(x[0],1),x[1],x[2]) for x in d])
print('   Han candidates with i within 1.5 deg:',[c for c in CAND if abs(BH['i']-c[1])<1.5],' (my r at 2460000.5: %.1f au)'%BH['r'])
# B. supp list (SkyDex, GCT, Giorgi, ...)
try:
    D=json.load(open(SC+'sd/supp.json')); hit=[]
    for o in D:
        try:
            if abs(o['i']-H['i'])<1.0 and abs(o['a']-H['a'])/H['a']<0.08 and abs(o['e']-H['e'])<0.08: hit.append((o['name'],o.get('mpc'),o['a'],o['e'],o['i'],o.get('node'),o.get('peri'),o['src'][:25]))
        except Exception: pass
    print('== B. supp.json (%d reported orbits, file of %s): di<1.0, da<8%%, de<0.08 ->'%(len(D),time.strftime('%d %b %H:%M',time.gmtime(os.path.getmtime(SC+'sd/supp.json')))),len(hit))
    for h in hit: print('    ',h,' dnode %.1f'%(((h[5] or 999)-H['node']+180)%360-180) if h[5] is not None else '')
except Exception as e: print('supp.json failed',e)
for f,cols in [(SC+'mpc/gct-archive-407-tnos.csv',('a_au','e','i_deg','node_deg','peri_deg')),(SC+'mpc/sky-hunt-itf-links-2026-12.csv',('a_au','e','i_deg','node_deg','peri_deg')),(SC+'sd/supp/Table_S1_catalogue.csv',('a_au','e','i_deg','node_deg','argp_deg'))]:
    import csv; R=list(csv.DictReader(open(f,encoding='utf-8',errors='ignore'))); hit=[]
    for r in R:
        try:
            a,e,i=float(r[cols[0]]),float(r[cols[1]]),float(r[cols[2]])
            if abs(i-H['i'])<1.5 and abs(a-H['a'])/H['a']<0.12: hit.append((list(r.values())[0],a,e,i,r[cols[3]],r[cols[4]]))
        except Exception: pass
    print('   %s: %d rows; di<1.5 and da<12%%:'%(os.path.basename(f),len(R)),hit)
# C. broad text scan of the SkyDex clone: lines holding both my a and my i (helio or bary, +-0.15)
n=0; hits=[]
for f in glob.glob(SC+'sd/skydex/findings/**/*',recursive=True):
    if not f.endswith(('.csv','.md','.json','.txt','.yaml','.yml')) or os.path.getsize(f)>3e7: continue
    n+=1
    try:
        for line in open(f,encoding='utf-8',errors='ignore'):
            if len(line)>4000: continue
            v=[float(x) for x in re.findall(r'(?<![\w.])\d{1,3}\.\d{1,6}(?![\w.])',line)]
            if not v: continue
            v=np.array(v)
            if any((np.abs(v-A['a'])<0.25).any() and (np.abs(v-A['i'])<0.12).any() and (np.abs(v-A['e'])<0.02).any() for A in (H,B,BH)): hits.append((f.split('findings/')[1][:60],line.strip()[:200]))
    except Exception: pass
print('== C. SkyDex clone, %d text files scanned for a line with my a (+-0.25), e (+-0.02) and i (+-0.12):'%n,len(hits))
for h in hits[:8]: print('    ',h)
# D. MPCORB by elements and by place at each orbit's last observation
f=sorted(glob.glob('/home/user/review7/mpc/MPCORB*.gz'))[-1:] or ['/home/user/tess_cache/known/MPCORB.DAT.gz']; f=f[0]
rows=[]; go=False
for line in gzip.open(f,'rt',errors='ignore'):
    if line.startswith('-----'): go=True; continue
    if not go or len(line)<200: continue
    try:
        a=float(line[92:103])
        if a<5.5: continue
        rows.append((line[166:194].strip(),float(line[26:35]),float(line[37:46]),float(line[48:57]),float(line[59:68]),float(line[70:79]),a,line[20:25],line[194:202],line[117:122].strip(),line[127:136].strip(),line[8:13].strip()))
    except Exception: pass
print('== D. MPC orbit file %s (%s UTC): %d orbits with a > 5.5 au'%(os.path.basename(f),time.strftime('%d %b %H:%M',time.gmtime(os.path.getmtime(f))),len(rows)))
hit=[r for r in rows if abs(r[4]-H['i'])<1.0 and abs(r[6]-H['a'])/H['a']<0.08 and abs(r[5]-H['e'])<0.08 and abs((r[3]-H['node']+180)%360-180)<8]
print('   by elements (di<1, da<8%, de<0.08, dnode<8):',len(hit))
for r in hit: print('     %-22s a %.2f e %.3f i %.2f node %.1f peri %.1f M %.1f  last %s arc %s obs %s H %s'%(r[0],r[6],r[5],r[4],r[3],r[2],r[1],r[8],r[10],r[9],r[11]))
def unpack(p):
    c={'I':1800,'J':1900,'K':2000}[p[0]]+int(p[1:3]); f=lambda ch: int(ch) if ch.isdigit() else ord(ch)-55
    return Time('%04d-%02d-%02d'%(c,f(p[3]),f(p[4])),scale='tt').jd
K=0.01720209895
def twobody(r,jd):
    """heliocentric ecliptic two-body place at jd -> equatorial vector"""
    M,w,node,i,e,a=np.radians(r[1]),np.radians(r[2]),np.radians(r[3]),np.radians(r[4]),r[5],r[6]
    M=M+K*a**-1.5*(jd-unpack(r[7])); E=M
    for _ in range(50): E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    x=a*(np.cos(E)-e); y=a*np.sqrt(1-e*e)*np.sin(E); cw,sw,cn,sn_,ci,si=np.cos(w),np.sin(w),np.cos(node),np.sin(node),np.cos(i),np.sin(i)
    X=(cn*cw-sn_*sw*ci)*x+(-cn*sw-sn_*cw*ci)*y; Y=(sn_*cw+cn*sw*ci)*x+(-sn_*sw+cn*cw*ci)*y; Z=si*sw*x+si*cw*y
    c,s_=np.cos(orb.OB),np.sin(orb.OB); return np.array([X,c*Y-s_*Z,s_*Y+c*Z])
near=[]; cache={}
for r in rows:
    try:
        if r[5]>=0.99: continue
        jd=Time('%s-%s-%s'%(r[8][:4],r[8][4:6],r[8][6:8]),scale='utc').jd
        if not 2455300<jd<2461450: continue
        if jd not in cache:
            a_,d_,_=geo([jd]); cache[jd]=(a_[0],d_[0],orb.earth(jd),orb.body(10,jd))
        a0,d0,ea,su=cache[jd]; v=twobody(r,jd)+su-ea; ra=np.degrees(np.arctan2(v[1],v[0]))%360; de=np.degrees(np.arcsin(v[2]/np.linalg.norm(v))); near.append((sep(ra,de,a0,d0),r))
    except Exception: pass
near.sort(key=lambda x:x[0]); print('   my orbit run to the date of each orbit\'s last observation (%d orbits, 2010 to 2026): nearest'%len(near))
for sp,r in near[:5]: print('     %.3f deg  %-22s a %.2f e %.3f i %.2f last %s arc %s obs %s'%(sp,r[0],r[6],r[5],r[4],r[8],r[10],r[9]))
sa=[(sp,r) for sp,r in near if r[8][:4]=='2026' and ('days' in r[10] or r[10][:4]=='2026' or r[10][:4]=='2025')]; print('   of these, objects last seen in 2026 with one-year or shorter arcs: %d; nearest'%len(sa),[(round(sp,2),r[0],r[10]) for sp,r in sa[:4]])
json.dump([(sp,r[0]) for sp,r in sa[:6]],open(name+'_shortarc.json','w'))
# E. isolated tracklets
jd0=np.arange(2455200.,2461500.,2.0); a_,d_,_=geo(jd0); ux=np.cos(np.radians(d_))*np.cos(np.radians(a_)); uy=np.cos(np.radians(d_))*np.sin(np.radians(a_)); uz=np.sin(np.radians(d_))
from scipy.interpolate import CubicSpline
cs=CubicSpline(jd0,np.c_[ux,uy,uz]); f='/home/user/review7/mpc/itf_new.txt.gz' if os.path.exists('/home/user/review7/mpc/itf_new.txt.gz') else SC+'mpc/itf.txt.gz'; n=0; found={}
ral,del_,tl,idl,lines=[],[],[],[],[]
for line in gzip.open(f,'rt',errors='ignore'):
    if len(line)<80 or line[14] in 'sSvVrR': continue
    try:
        y=int(line[15:19]); 
        if y<2010: continue
        mo=int(line[20:22]); dd=float(line[23:32]); ra=(int(line[32:34])+int(line[35:37])/60+float(line[38:44])/3600)*15; de=(int(line[45:47])+int(line[48:50])/60+float(line[51:56])/3600)*(-1 if line[44]=='-' else 1)
    except Exception: continue
    jd=367*y-int(7*(y+int((mo+9)/12))/4)+int(275*mo/9)+dd+1721013.5
    ral.append(ra); del_.append(de); tl.append(jd); idl.append(line[:12].strip()); lines.append(line[:80]); n+=1
ral,del_,tl=map(np.array,(ral,del_,tl)); u=cs(tl); v=np.c_[np.cos(np.radians(del_))*np.cos(np.radians(ral)),np.cos(np.radians(del_))*np.sin(np.radians(ral)),np.sin(np.radians(del_))]
sp=np.degrees(np.arccos(np.clip((u*v).sum(1)/np.linalg.norm(u,axis=1),-1,1)))*3600; k=np.where(sp<90)[0]
print('== E. MPC isolated tracklet file (%s UTC): %d observations since 2010; within 90 arcsec of my geocentric path: %d'%(time.strftime('%d %b %H:%M',time.gmtime(os.path.getmtime(f))),n,len(k)))
for i in k[:30]: print('     %5.1f"  %s'%(sp[i],lines[i]))
# F. JPL sb_ident
print('== F. JPL sb_ident (geocentre 500, half width 0.25 deg, two-pass)')
for date in sys.argv[2:]:
    jd=Time(date,scale='utc').tdb.jd; a_,d_,_=geo([jd]); ra,de=a_[0],d_[0]
    hh=ra/15; rs='%02d-%02d-%05.2f'%(int(hh),int(hh*60)%60,(hh*3600)%60); ad=abs(de); ds=('M' if de<0 else '')+'%02d-%02d-%04.1f'%(int(ad),int(ad*60)%60,(ad*3600)%60)
    try:
        r=requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api',params={'sb-kind':'a','mpc-code':'500','obs-time':date.replace('T','_'),'fov-ra-center':rs,'fov-dec-center':ds,'fov-ra-hwidth':'0.25','fov-dec-hwidth':'0.25','two-pass':'true','mag-required':'false'},headers=UA,timeout=120).json()
        F_=r.get('fields_second') or r.get('fields_first') or []; Dd=r.get('data_second_pass') or r.get('data_first_pass') or []
        out=[]
        for row in Dd:
            try:
                h_,m_,s_=row[1].split(':'); rr=(int(h_)+int(m_)/60+float(s_)/3600)*15; q=row[2].replace("'",':').replace('"','').split(':') if ':' not in row[2] else row[2].split(':'); sg=-1 if row[2].strip().startswith('-') else 1; dd_=sg*(abs(int(q[0]))+int(q[1])/60+float(q[2])/3600); out.append((round(float(sep(rr,dd_,ra,de))*3600),row[0].strip(),row[-2] if len(row)>8 else ''))
            except Exception as ex: out.append((None,row[0],str(row[1:3])))
        out.sort(key=lambda x:(x[0] is None,x[0])); print('   %s place %.5f %+.5f: %d bodies in the box; nearest (arcsec, name):'%(date,ra,de,len(Dd)),out[:3], '' if Dd else str(r)[:200])
    except Exception as ex: print('   %s no answer: %s'%(date,ex))
