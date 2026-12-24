"""MPC orbit file and daily update: like elements, and every orbit beyond 6 au by two-body place on several dates. Control: numbered objects near each path must come out at their JPL place (see jpl.py), and an object taken from the file must find itself."""
import gzip,json,numpy as np; from path import *; from astropy.time import Time
def ue(s):
    c={'I':1800,'J':1900,'K':2000}[s[0]]+int(s[1:3]); g=lambda h:int(h) if h.isdigit() else ord(h)-55; return Time('%04d-%02d-%02d'%(c,g(s[3]),g(s[4])),scale='tt').jd
R=[];N=[];ec={}
for fn,op in(('MPCORB.DAT.gz',gzip.open),('DAILY.DAT',open)):
    c=0
    for l in op(S+'shared/'+fn,'rt',encoding='latin1'):
        if len(l)<160: continue
        try: e=l[20:25]; ec.setdefault(e,None) or ec.__setitem__(e,ue(e)); R.append((ec[e],float(l[26:35]),float(l[37:46]),float(l[48:57]),float(l[59:68]),float(l[70:79]),float(l[92:103]),float(l[8:13]) if l[8:13].strip() else np.nan)); N.append((l[:7].strip(),l[166:194].strip(),l[194:202],l[117:136].strip(),fn[:5])); c+=1
        except (ValueError,KeyError,IndexError): pass
    print(fn,c,'newest',max(n[2] for n in N if n[4]==fn[:5]))
ep,M0,w,O,i,e,a,H=np.array(R).T
def place(jd,j=slice(None)):
    A,E_,I,O_,W_=a[j],e[j],np.radians(i[j]),np.radians(O[j]),np.radians(w[j]); M=np.radians(M0[j])+.01720209895/A**1.5*(jd-ep[j]); E=M+E_*np.sin(M)
    for _ in range(50): E=E-(E-E_*np.sin(E)-M)/(1-E_*np.cos(E))
    x,y=A*(np.cos(E)-E_),A*np.sqrt(1-E_**2)*np.sin(E); X=(np.cos(W_)*np.cos(O_)-np.sin(W_)*np.sin(O_)*np.cos(I))*x+(-np.sin(W_)*np.cos(O_)-np.cos(W_)*np.sin(O_)*np.cos(I))*y; Y=(np.cos(W_)*np.sin(O_)+np.sin(W_)*np.cos(O_)*np.cos(I))*x+(-np.sin(W_)*np.sin(O_)+np.cos(W_)*np.cos(O_)*np.cos(I))*y; Z=np.sin(W_)*np.sin(I)*x+np.cos(W_)*np.sin(I)*y
    q=np.radians(23.4392911); v=np.array([X,Y*np.cos(q)-Z*np.sin(q),Y*np.sin(q)+Z*np.cos(q)])+(pos(10,jd)-pos(399,jd))[:,None]; r=np.linalg.norm(v,axis=0); return np.degrees(np.arctan2(v[1],v[0]))%360,np.degrees(np.arcsin(v[2]/r)),r
far=np.where((a>6)&(e<.999))[0]; print('orbits beyond 6 au',len(far)); da=lambda x,y:abs((x-y+180)%360-180); out={}
for k,(x,t) in states().items():
    if k=='A6': continue
    P=Path(x,t); L=elements(P.x,t); m=np.where((abs(a/L['a']-1)<.12)&(abs(e-L['e'])<.12)&(abs(i-L['i'])<1.5)&(da(O,L['node'])<5))[0]; print('==',k,'like elements (a 12%, e .12, i 1.5, node 5):',len(m))
    for j in m: print('    a %.2f e %.3f i %.2f node %.1f peri %.1f'%(a[j],e[j],i[j],O[j],w[j]),N[j])
    rec=[]
    for d in ('2015-03-08','2018-10-02','2020-02-03','2023-01-28','2025-09-01','2026-12-24'):
        jd=Time(d).tdb.jd; p=[float(q[0]) for q in P.geo(jd)]; A,D,r=place(jd,far); s=sep(A,D,p[0],p[1]); z=np.argsort(s)[:3]; print('  ',d,'path %.3f %.3f delta %.1f'%tuple(p),'nearest:',[('%.2f deg'%s[q],'a %.1f i %.1f delta %.1f'%(a[far[q]],i[far[q]],r[q]),N[far[q]][1]) for q in z]); rec.append((d,round(float(s.min()),3),N[far[z[0]]][1]))
    out[k]=dict(like=[N[j] for j in m],nearest=rec)
j=far[len(far)//2]; L=(a[j],e[j],i[j],O[j]); print('control',N[j][1],'finds itself:',((abs(a/L[0]-1)<.12)&(abs(e-L[1])<.12)&(abs(i-L[2])<1.5)&(da(O,L[3])<5))[j])
json.dump(out,open(S+'known/orbfile.json','w'),indent=1)
