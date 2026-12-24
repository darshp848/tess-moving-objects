"""Page-level random access to the public OnboardDetectionAfXp parquet files over HTTP Range.
Pages hold 20,000 rows (about 6 s of observing), sorted by transit_id."""
import requests,struct,numpy as np,time,threading,re,os
import pyarrow as pa
BASE='https://cdn.gea.esac.esa.int/Gaia/gdr4/Auxiliary/OnboardDetectionAfXp/'
_l=threading.local()
def ses():
    if not hasattr(_l,'s'):_l.s=requests.Session()
    return _l.s
def get(u,a,b,tries=6):
    "bytes a..b-1; a<0 means the last -a bytes"
    h={'Range':f'bytes={a}' if a<0 else f'bytes={a}-{b-1}'}
    for k in range(tries):
        try:
            r=ses().get(u,headers=h,timeout=(15,60))
            if r.status_code==206 and (a<0 or len(r.content)==b-a):return r.content
        except requests.RequestException:pass
        time.sleep(.5*2**k)
    raise IOError(u)
class Th:
    "minimal thrift compact reader -> {field id: value}"
    def __init__(s,b,p=0):s.b=b;s.p=p
    def v(s):
        r=k=0
        while 1:
            c=s.b[s.p];s.p+=1;r|=(c&127)<<k;k+=7
            if c<128:return r
    def z(s):
        n=s.v();return (n>>1)^-(n&1)
    def val(s,t):
        if t in(1,2):return t==1
        if t==3:s.p+=1;return s.b[s.p-1]
        if t in(4,5,6):return s.z()
        if t==7:s.p+=8;return struct.unpack('<d',s.b[s.p-8:s.p])[0]
        if t==8:
            n=s.v();s.p+=n;return s.b[s.p-n:s.p]
        if t in(9,10):
            c=s.b[s.p];s.p+=1;n=c>>4;e=c&15
            if n==15:n=s.v()
            if e in(1,2):
                s.p+=n;return [x==1 for x in s.b[s.p-n:s.p]]
            return [s.val(e) for _ in range(n)]
        if t==12:return s.st()
        raise ValueError(t)
    def st(s):
        d={};f=0
        while 1:
            c=s.b[s.p];s.p+=1
            if c==0:return d
            f=f+(c>>4) if c>>4 else s.z()
            d[f]=s.val(c&15)
COL=dict(tid=1,rrt=2,g=7,ra=8,dec=9,vo=10)
def index(path):
    """page table of one file: tidmin, tidmax, nrow and per column (offset,size)"""
    u=BASE+path;tail=get(u,-600000,0);n=struct.unpack('<I',tail[-8:-4])[0]
    if n+8>len(tail):tail=get(u,-(n+400000),0)
    m=Th(tail[-8-n:-8]).st();end=None
    cols=[g[1] for g in m[4]]
    lo=min(min(c[5-1],c[7-1]) for g in cols for c in g)
    fs=int(ses().head(u,timeout=60).headers['Content-Length'])
    st=fs-len(tail)
    if lo<st:tail=get(u,lo,fs);st=lo
    out=[]
    for g in cols:
        c=g[1];ci=Th(tail,c[6]-st).st()
        mn=np.frombuffer(b''.join(ci[2]),'<i8');mx=np.frombuffer(b''.join(ci[3]),'<i8')
        first=None;rec=[mn,mx]
        nr=None
        for k,j in COL.items():
            pl=Th(tail,g[j][4]-st).st()[1];fr=np.array([p.get(3,0) for p in pl])
            if first is None:first=fr
            assert len(fr)==len(first) and (fr==first).all(),(path,k)
            rec+= [np.array([p[1] for p in pl]),np.array([p[2] for p in pl])]
            do=g[j][3].get(11) or 0   # dictionary page offset, 0 if none
            rec+= [np.full(len(pl),do)]
        out.append(np.array(rec,dtype=np.int64))
    return np.concatenate(out,axis=1)
import numba as nb
@nb.njit(cache=True)
def hyb(b,bw,n):
    "RLE / bit-packed hybrid"
    out=np.empty(n,np.int32);p=0;i=0;nby=(bw+7)//8;mask=(1<<bw)-1
    while i<n:
        r=0;k=0
        while True:
            c=int(b[p]);p+=1;r|=(c&127)<<k;k+=7
            if c<128:break
        if r&1:
            m=(r>>1)*8;acc=0;nbit=0
            for _ in range(m):
                while nbit<bw:
                    acc|=int(b[p])<<nbit;p+=1;nbit+=8
                if i<n:out[i]=acc&mask;i+=1
                acc>>=bw;nbit-=bw
        else:
            v=0
            for q in range(nby):v|=int(b[p])<<(8*q);p+=1
            for _ in range(min(r>>1,n-i)):out[i]=v;i+=1
    return out
def _raw(b):
    t=Th(b);h=t.st();p=t.p
    return h,(pa.Codec('zstd').decompress(b[p:p+h[3]],h[2]).to_pybytes() if h[2] else b'')
def dictionary(b,dt):
    h,raw=_raw(b);assert h[1]==2,h
    return np.frombuffer(raw,dt)
def decode(b,dt,dic=None):
    "one data page (v1), nullable column without nulls; PLAIN or dictionary"
    h,raw=_raw(b);d=h[5];nv=d[1];assert h[1]==0,h
    L=struct.unpack('<I',raw[:4])[0];q=4+L
    nn=hyb(np.frombuffer(raw,np.uint8,L,4),1,nv)
    if d[2]==0:x=np.frombuffer(raw,dt,offset=q)
    else:
        bw=raw[q];m=int(nn.sum());x=dic[hyb(np.frombuffer(raw,np.uint8,offset=q+1),bw,m)] if bw else np.full(m,dic[0])
    if len(x)==nv:return x
    y=np.full(nv,-9999 if dt[1]=='i' else np.nan,dt);y[nn==1]=x;return y
DT=dict(tid='<i8',rrt='<i4',g='<i4',ra='<f4',dec='<f4',vo='<i4')
NC=3
def slot(k):return 2+NC*list(COL).index(k)
_dc={};_dl=threading.Lock()
def fetch(path,row,cols=('tid','ra','dec','g')):
    "row = one column of the page table"
    out={}
    for k in cols:
        o,s,do=(int(v) for v in row[slot(k):slot(k)+3]);dic=None
        if do:
            key=(path,k,do)
            if key not in _dc:
                b=get(BASE+path,do,do+20000)
                try:dic=dictionary(b,DT[k])
                except Exception:dic=dictionary(get(BASE+path,do,do+400000),DT[k])
                with _dl:_dc[key]=dic
            dic=_dc[key]
        out[k]=decode(get(BASE+path,o,o+s),DT[k],dic)
    return out
