"""DECam exposures of the NSC DR2 exposure table near the predicted path (within 1.2 deg of the middle), then the CCD by the chip table. Names, times, filters only."""
from joint import *; import requests,csv,io
P=np.load(D+(sys.argv[3] if len(sys.argv)>3 else 'post.npy'))[:300]; lo,hi=float(sys.argv[1]),float(sys.argv[2]); O,_=orbits(P,[m0+lo,m0+hi])
def tap(q):
    for k in range(3):
        try:
            t=requests.get('https://datalab.noirlab.edu/tap/sync',params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q,MAXREC=200000),timeout=(10,110)).text
            if not t.lstrip().startswith('<'): return list(csv.DictReader(io.StringIO(t)))
            print(t[-300:])
        except requests.RequestException as e: print(type(e).__name__)
    return []
def place(t):
    U=O.seen(*observer(t,'W84'))[0]; m=np.median(U,1); ra,de=[float(v) for v in known.unit2sky(m/np.linalg.norm(m))]; e,n=f.offsets(U,ra,de); return ra,de,e,n
if __name__=='__main__':
    out=[]
    for a in np.arange(lo,hi,40.):
        b=min(a+40,hi); c=[place(m0+x) for x in np.linspace(a,b,9)]; r=[x[0] for x in c]; d=[x[1] for x in c]; ex=max(np.percentile(np.hypot(x[2],x[3]),95) for x in c)/3600
        R=tap(f"SELECT exposure,mjd,filter,exptime,ra,dec,depth95 FROM nsc_dr2.exposure WHERE mjd BETWEEN {m0+a:.3f} AND {m0+b:.3f} AND ra BETWEEN {min(r)-1.6-ex:.3f} AND {max(r)+1.6+ex:.3f} AND dec BETWEEN {min(d)-1.3-ex:.3f} AND {max(d)+1.3+ex:.3f}")
        for q in R:
            t=float(q['mjd'])+float(q['exptime'])/2/86400; ra,de,e,n=place(t); s=np.hypot((float(q['ra'])-ra)*np.cos(np.radians(de)),float(q['dec'])-de); half=np.percentile(np.hypot(e,n),95)/3600
            if s<1.1+half: out.append((round(t-m0,3),q['exposure'],q['filter'],q['exptime'],q['depth95'],round(s,2),round(half*3600),round(ra,5),round(de,5)))
    for o in sorted(out,key=lambda o:abs(o[0])): print(*o)
