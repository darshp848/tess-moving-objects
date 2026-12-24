"""s30_view.py CHAIN MJD0 MJD1 STEP OUT [LAYER]: Legacy Surveys viewer exposures that hold the predicted place at their own time. Lists only.
Used because the Data Lab database did not answer. Resumable by date range."""
import s30_orb as orb,sys,re,json,numpy as np,archives as A; from concurrent.futures import ThreadPoolExecutor
ch=np.load(orb.W+sys.argv[1]); C=ch[::max(1,len(ch)//200)]; a0,a1,st=map(float,sys.argv[2:5]); LAY=sys.argv[6] if len(sys.argv)>6 else 'ls-dr10'
def lst(ra,de):
    t=A.get('https://www.legacysurvey.org/viewer/exposures/',dict(ra=f'{ra:.5f}',dec=f'{de:.5f}',layer=LAY)).text; out={}
    for m in re.finditer(r'CCD\s*<a[^>]*?/viewer/ccd/%s/(decam-\d+-\w+)\.xhtml.*?observed'%LAY,t,re.S):
        k=re.search(r'c4d_\d{6}_\d{6}',m.group(0)); b=re.search(r'decam\s+(\w)\s+\d+',re.sub('<[^>]*>',' ',m.group(0)))
        if k: out[k.group(0)]=(m.group(1),b.group(1) if b else '?')
    return out
def mj(k): y=k[4:]; return orb.Time(f'20{y[:2]}-{y[2:4]}-{y[4:6]}T{y[7:9]}:{y[9:11]}:{y[11:13]}').mjd
def jobs():
    T=np.arange(a0,a1,st); S=orb.sky(C[:1],[orb.obs(t,'geo') for t in T])[:,:,0]; sun=[]
    for t,s in zip(T,S):
        e=orb.obs(t,'geo')[1]; k=int(round(t+2400000.5-orb.TG[0])); d=orb.PG[k,0]-e; sun.append(orb.link.unit(*s)@d/np.linalg.norm(d))
    return [(t,*s) for t,s,c in zip(T,S,sun) if c<np.cos(np.radians(55))]
if __name__=='__main__':
    near={}; bad=0; J=jobs()
    def g(j):
        try: return j,lst(j[1],j[2])
        except Exception as x: return j,None
    with ThreadPoolExecutor(5) as ex:
        for i,(j,L) in enumerate(ex.map(g,J)):
            if L is None: bad+=1; continue
            for k,v in L.items():
                if abs(mj(k)-j[0])<=st+1: near[k]=v
            if i%100==0: print(i,len(J),len(near),'failed',bad,flush=True)
    out=[]
    ks=sorted(near); S=orb.sky(C,[orb.obs(mj(k)+45/86400,'decam') for k in ks]) if ks else []
    for k,s in zip(ks,S):
        m=np.median(s,1); L=g((0,*m))[1] or {}; h=L.get(k); c=np.cos(np.radians(m[1])); 
        if h: out.append(dict(image=k,ccd=h[0],band=h[1],mjd0=mj(k),ra=float(m[0]),dec=float(m[1]),sdE=float(s[0].std()*3600*c),sdN=float(s[1].std()*3600),nother=len(L)-1)); print(k,h,'%.5f %.5f sd %.1f %.1f'%(*m,out[-1]['sdE'],out[-1]['sdN']),'images at this place',len(L),flush=True)
    json.dump(out,open(orb.W+sys.argv[5],'w')); print('queries',len(J),'failed',bad,'near in time',len(ks),'hold the place',len(out))
