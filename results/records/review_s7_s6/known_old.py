"""My orbit run back to the last-observation date of every distant MPC orbit last seen before 2010, and all short-arc orbits of any a last seen 2025-2026."""
import numpy as np, sys, gzip, warnings
sys.path.insert(0,'/home/user/review7'); import orb
from astropy.time import Time
warnings.filterwarnings('ignore')
K=0.01720209895
def unpack(p):
    c={'I':1800,'J':1900,'K':2000}[p[0]]+int(p[1:3]); f=lambda ch: int(ch) if ch.isdigit() else ord(ch)-55
    return Time('%04d-%02d-%02d'%(c,f(p[3]),f(p[4])),scale='tt').jd
def twobody(r,jd):
    M,w,node,i,e,a=np.radians(r[1]),np.radians(r[2]),np.radians(r[3]),np.radians(r[4]),r[5],r[6]
    M=M+K*a**-1.5*(jd-unpack(r[7])); E=M
    for _ in range(60): E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    x=a*(np.cos(E)-e); y=a*np.sqrt(1-e*e)*np.sin(E); cw,sw,cn,sn_,ci,si=np.cos(w),np.sin(w),np.cos(node),np.sin(node),np.cos(i),np.sin(i)
    X=(cn*cw-sn_*sw*ci)*x+(-cn*sw-sn_*cw*ci)*y; Y=(sn_*cw+cn*sw*ci)*x+(-sn_*sw+cn*cw*ci)*y; Z=si*sw*x+si*cw*y
    c,s_=np.cos(orb.OB),np.sin(orb.OB); return np.array([X,c*Y-s_*Z,s_*Y+c*Z])
def sep(a1,d1,a2,d2):
    a1,d1,a2,d2=map(np.radians,(a1,d1,a2,d2)); return np.degrees(np.arccos(np.clip(np.sin(d1)*np.sin(d2)+np.cos(d1)*np.cos(d2)*np.cos(a1-a2),-1,1)))
old=[];short=[]; go=False
for line in gzip.open('/home/user/review7/mpc/MPCORB_new.DAT.gz','rt',errors='ignore'):
    if line.startswith('-----'): go=True; continue
    if not go or len(line)<200: continue
    try:
        a=float(line[92:103]); e=float(line[70:79]); last=line[194:202]; arc=line[127:136].strip()
        r=(line[166:194].strip(),float(line[26:35]),float(line[37:46]),float(line[48:57]),float(line[59:68]),e,a,line[20:25],last,line[117:122].strip(),arc)
        if e>=0.99: continue
        if a>5.5 and last<'20100101' and last>'19900101': old.append(r)
        elif a<=5.5 and last>='20250101' and 'days' in arc: short.append(r)
    except Exception: pass
print('distant orbits last seen 1990 to 2009: %d; orbits with a <= 5.5 au, last seen 2025-2026, arc given in days: %d'%(len(old),len(short)))
for name in sys.argv[1:]:
    S=np.load(name+'_state.npy'); t0,s=S[0],S[1:]; P=orb.Prop(s,t0,2447900.,2461500.); cache={}; out=[]
    for r in old+short:
        try:
            jd=Time('%s-%s-%s'%(r[8][:4],r[8][4:6],r[8][6:8]),scale='utc').jd
            if jd not in cache:
                ea=orb.earth(jd); a_,d_,_=orb.radec(P,np.array([jd]),np.array([ea])); cache[jd]=(a_[0],d_[0],ea,orb.body(10,jd))
            a0,d0,ea,su=cache[jd]; v=twobody(r,jd)+su-ea; ra=np.degrees(np.arctan2(v[1],v[0]))%360; de=np.degrees(np.arcsin(v[2]/np.linalg.norm(v))); out.append((float(sep(ra,de,a0,d0)),r[0],r[6],r[5],r[4],r[8],r[10]))
        except Exception as ex: pass
    out.sort(); print(name,'nearest:',[(round(o[0],2),)+o[1:] for o in out[:4]])
    for nm in ('2003 UE292','2003 LE7'): print('   ',nm,[(round(o[0],2),o[5]) for o in out if o[1]==nm])
