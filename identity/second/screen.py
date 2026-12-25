"""Own position screen. Every line, exact place (no coarse filter), observer from site or satellite line."""
import sys,json,subprocess,csv,glob,time
from core import *
from numba import prange
NAMES=['A19','A24','A27','A32','A14','A2','A5','A13','A11','A1','A6','A7']
def load(ground):
    o=json.load(open(HERE+'/ours.json')); g=json.load(open(ground)); L=[]
    for k in NAMES:
        if k in o: L.append((k,np.array(o[k]['state']),o[k]['epoch'],np.array(o[k]['cov'])))
        else: L.append((k,np.array(g[k]['state']),g[k]['epoch'],None))
    return L
TS=2433200.5; TE=2461500.5; H=4.0; SG=5.0
def tables(L):
    N=int((TE-TS)/H)+2; tab=np.zeros((len(L),N,9)); gs=np.arange(TS+400,TE,SG); sig=np.zeros((len(L),len(gs)))
    o=earth(gs)
    for i,(k,y,ep,cov) in enumerate(L):
        def nodes(y):
            y0=move(y,ep,TS+round((ep-TS)/H)*H); e0=TS+round((ep-TS)/H)*H; n0=int(round((e0-TS)/H))
            b=propagate(y0,e0,-H,n0,BT,GM,T0,A,B,CC); f=propagate(y0,e0,H,N-1-n0,BT,GM,T0,A,B,CC); return np.vstack([b[::-1],f[1:]])
        tab[i]=nodes(y)
        if cov is None: continue
        w,V=np.linalg.eigh(cov); p0=posmany(tab[i],TS,H,gs)-o; r=np.linalg.norm(p0,axis=1); u=p0/r[:,None]
        e=np.stack([-u[:,1],u[:,0],0*r],1); e/=np.linalg.norm(e,axis=1)[:,None]; n=np.cross(u,e); C2=np.zeros((len(gs),2,2))
        for j in range(6):
            d=V[:,j]*np.sqrt(max(w[j],0))*.3; q=(posmany(nodes(y+d),TS,H,gs)-posmany(nodes(y-d),TS,H,gs))/.6
            x=np.stack([(q*e).sum(1),(q*n).sum(1)],1)/r[:,None]*AS; C2+=x[:,:,None]*x[:,None,:]
        sig[i]=np.sqrt(np.linalg.eigvalsh(C2)[:,1])
    return tab,gs,sig
@njit(cache=True)
def tok(b,i0,i1,o):
    n=0; i=i0; o[:]=0
    while i<i1 and n<3:
        while i<i1 and b[i]==32: i+=1
        if i>=i1: break
        v=0.; f=0.; ok=False
        while i<i1 and b[i]!=32:
            c=b[i]
            if 48<=c<=57:
                ok=True
                if f==0: v=v*10+c-48
                else: v+=(c-48)*f; f*=.1
            elif c==46: f=.1
            elif c!=43 and c!=45: return -1
            i+=1
        if ok: o[n]=v; n+=1
    return n
@njit(cache=True)
def parse(b,st):
    """st: line starts (80 columns). returns arrays"""
    n=len(st); jd=np.full(n,np.nan); ra=np.full(n,np.nan); de=np.full(n,np.nan); sat=np.full((n,3),np.nan); o=np.zeros(3); x=np.zeros(3)
    for k in range(n):
        s=st[k]; t=b[s+14]
        if t==115 or t==118 or t==114: # s v r second lines
            if t==115 and k>0:
                u=1/149597870.7 if b[s+32]==49 else 1.0; g=True
                for a,(p,q) in enumerate(((34,46),(46,58),(58,70))):
                    neg=False
                    for i in range(p,q):
                        if b[s+i]==45: neg=True
                    if tok(b,s+p,s+q,o)<1: g=False
                    x[a]=(-o[0] if neg else o[0])*u
                if g: sat[k-1]=x
            continue
        if tok(b,s+15,s+32,o)<3: continue
        Y,M,D=int(o[0]),int(o[1]),o[2]; a=(14-M)//12; y=Y+4800-a; m=M+12*a-3
        j=D+(153*m+2)//5+365*y+y//4-y//100+y//400-32045-.5
        q=tok(b,s+32,s+44,o)
        if q<1: continue
        r=o[0] if (q==1) else (o[0]+o[1]/60+o[2]/3600)*15
        q=tok(b,s+44,s+56,o)
        if q<1: continue
        d=o[0]+o[1]/60+o[2]/3600
        for i in range(44,48):
            if b[s+i]==45: d=-d; break
        jd[k]=j; ra[k]=r; de[k]=d
    return jd,ra,de,sat
@njit(parallel=True,cache=True)
def compare(tt,ut,ra,de,sat,site,ET,EDT,T0,tab,TS,H,sig,gs0,SG,wide):
    n=len(tt); m=tab.shape[0]; hit=np.zeros((n,m),np.uint8); off=np.zeros((n,m,2),np.float32)
    for k in prange(n):
        if not (ut[k]>2433282.5 and ut[k]<2461490.) or not np.isfinite(ra[k]+de[k]): continue
        o=np.zeros(3); p=np.zeros(3); herm(ET,(tt[k]-T0)/EDT,EDT,o)
        if np.isfinite(sat[k,0]):
            for i in range(3): o[i]+=sat[k,i]
        elif np.isfinite(site[k,0]):
            T=(ut[k]-2451545.); th=np.radians((280.46061837+360.98564736629*T)%360.)+site[k,0]
            o[0]+=site[k,1]*np.cos(th); o[1]+=site[k,1]*np.sin(th); o[2]+=site[k,2]
        a=np.radians(ra[k]); d=np.radians(de[k]); ca,sa,cd,sd=np.cos(a),np.sin(a),np.cos(d),np.sin(d)
        for j in range(m):
            x=(tt[k]-TS)/H; quint(tab[j],x,H,p); r=np.sqrt((p[0]-o[0])**2+(p[1]-o[1])**2+(p[2]-o[2])**2)
            for _ in range(2):
                quint(tab[j],x-r/173.1446326742403/H,H,p); r=np.sqrt((p[0]-o[0])**2+(p[1]-o[1])**2+(p[2]-o[2])**2)
            X=(p[0]-o[0])/r; Y=(p[1]-o[1])/r; Z=(p[2]-o[2])/r
            z=cd*ca*X+cd*sa*Y+sd*Z; q=(tt[k]-gs0)/SG; i=max(0,min(sig.shape[1]-2,int(q))); s=sig[j,i]
            hit[k,j]=1
            if s*3>3600: hit[k,j]=2
            if z<.9: off[k,j,0]=1e9; continue
            e=-(-sa*X+ca*Y)/z*206264.806; nn=-(-sd*ca*X-sd*sa*Y+cd*Z)/z*206264.806
            off[k,j,0]=e; off[k,j,1]=nn
            if hit[k,j]==1 and e*e+nn*nn<(wide+15*s)**2: hit[k,j]=3
    return hit,off
SITEA={}
for k,(l,c,z) in SITE.items(): SITEA[k.encode()]=(l,c*RE,z*RE) if c>0 or z!=0 else (np.nan,)*3
class Scr:
    def __init__(s,L):
        s.L=L; s.tab,s.gs,s.sig=tables(L); s.rows={}; s.near={}; s.n={}; s.nt={}
    def run(s,lst,jd,ra,de,sat,stn,textf):
        u,inv=np.unique(stn,return_inverse=True); T=np.array([SITEA.get(bytes(x),(np.nan,)*3) for x in u]).reshape(-1,3); tt=utc2tt(np.nan_to_num(jd,nan=2451545.))
        hit,off=compare(tt,jd,ra,de,sat,T[inv.ravel()],ET,EDT,T0,s.tab,TS,H,s.sig,s.gs[0],SG,300.)
        s.n[lst]=s.n.get(lst,0)+int((hit[:,0]>0).sum())
        for j,(k,*_) in enumerate(s.L):
            s.nt[(k,lst)]=s.nt.get((k,lst),0)+int((hit[:,j]==2).sum())
            d=np.hypot(off[:,j,0],off[:,j,1]); d[(hit[:,j]!=1)&(hit[:,j]!=3)]=9e9
            if len(d):
                i=int(np.argmin(d))
                if d[i]<s.near.get((k,lst),(9e9,))[0]: s.near[(k,lst)]=(float(d[i]),textf(i))
            for i in np.where(hit[:,j]==3)[0]:
                gi=min(len(s.gs)-1,max(0,int((tt[i]-s.gs[0])/SG)))
                s.rows.setdefault(k,[]).append([lst,float(jd[i]),float(ra[i]),float(de[i]),bytes(stn[i]).decode(),float(off[i,j,0]),float(off[i,j,1]),float(3*s.sig[j,gi]),textf(i),[float(v) for v in sat[i]] if np.isfinite(sat[i,0]) else None])
    def save(s,fn):
        json.dump(dict(rows=s.rows,near={'%s|%s'%k:v for k,v in s.near.items()},n=s.n,nt={'%s|%s'%k:v for k,v in s.nt.items() if v}),open(fn,'w'))
def obs80(s,lst,fn):
    P=subprocess.Popen(['zcat',fn],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL); rest=b''; t=time.time(); tot=0
    while True:
        c=P.stdout.read(80_000_000); last=not c; buf=rest+c
        if not buf: break
        if last: cut=len(buf)
        else:
            cut=buf.rfind(b'\n')+1; p=buf.rfind(b'\n',0,cut-1)+1
            if buf[p+14:p+15] in b'SVR': cut=p
        rest=buf[cut:]; b=np.frombuffer(buf[:cut]+b' '*81,np.uint8); nl=np.where(b[:cut]==10)[0]; st=np.concatenate([[0],nl+1]); en=np.concatenate([nl,[cut]]); st=st[(en-st)>=78]
        jd,ra,de,sat=parse(b,st); 
        stn=np.stack([b[st+77],b[st+78],b[st+79]],1).copy().view('S3').ravel(); B_=buf
        s.run(lst,jd,ra,de,sat,stn,lambda i:B_[st[i]:st[i]+80].decode('latin1')); tot+=len(st)
        print(lst,tot,'lines %.0f s'%(time.time()-t),flush=True)
        if last: break
def table(s,lst,R):
    """R: name,jd,ra,dec,stn,sat"""
    s.run(lst,np.array([r[1] for r in R],float),np.array([r[2] for r in R],float),np.array([r[3] for r in R],float),np.array([r[5] or (np.nan,)*3 for r in R],float),np.array([r[4].encode() for r in R],'S3'),lambda i:R[i][0])
if __name__=='__main__':
    s=Scr(load(sys.argv[1])); print('tables',{k[0]:'%.1f %.1f'%(3*x.min(),3*x.max()) for k,x in zip(s.L,s.sig)},flush=True)
    R=[]
    for f in sorted(glob.glob(DL+'/sift/x/anc/*.psv')):
        for r in read_psv(f):
            sat=None
            if r.get('sys','').startswith('ICRF') and r.get('pos1'): sat=[float(r[x])/(AU if 'KM' in r['sys'] else 1) for x in ('pos1','pos2','pos3')]
            R.append((r.get('trkSub') or r.get('provID') or r.get('permID'),iso(r['obsTime']),float(r['ra']),float(r['dec']),r['stn'],sat))
    table(s,'sift',R)
    R=[(r['fmg_name']+'/'+r['catalogue_name'],float(r['mjd_mid_utc'])+2400000.5,float(r['ra_deg']),float(r['dec_deg']),r['station'],None) for r in csv.DictReader(open(DL+'/giorgi/Table_S4_L2_astrometry.csv'))]
    table(s,'S4',R)
    R=[(r['catalogue_name']+'/'+r['fmg_name'],float(r['mjd_mid_utc'])+2400000.5,float(r['ra_deg']),float(r['dec_deg']),r['station'],None) for r in csv.DictReader(open(DL+'/giorgi/Table_S5_linked_detections.csv'))]
    table(s,'S5',R)
    for x in ('mpec','neocp','skydex'):
        R=[(r['name'],float(r['jd_utc']),float(r['ra_deg']),float(r['dec_deg']),(r['station'] or '500')[:3],None) for r in csv.DictReader(open(DL+'/../lists/%s_pos.csv'%x)) if r['ra_deg'] and r['jd_utc']]
        table(s,x,R)
    print(s.n,flush=True)
    for l,f in (('cmt','CmtObs'),('itf','itf'),('unn','UnnObs')): obs80(s,l,DL+'/mpc/%s.txt.gz'%f); s.save(HERE+'/screen.json')
    print('done',s.n,flush=True)
