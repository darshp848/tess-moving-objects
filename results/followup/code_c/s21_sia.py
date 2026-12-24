"""s21_sia.py CLOUD MJD0 MJD1 STEP SIZE: Data Lab SIA (calibrated, raw and archive collections) at places along the path. Lists only."""
import s21_orb as orb,sys,re,requests,numpy as np; from concurrent.futures import ThreadPoolExecutor
P=np.load(orb.W+sys.argv[1]); C=P[::max(1,len(P)//200)]; a0,a1,st,sz=map(float,sys.argv[2:6]); J=[(t,c) for c in ('calibrated_all','nsa') for t in np.arange(a0,a1,st)]
S={t:np.median(orb.sky(C,[orb.obs(t,'geo')])[0],1) for t in np.arange(a0,a1,st)}
def g(j):
    t,c=j; m=S[t]
    try: r=requests.get(f'https://datalab.noirlab.edu/sia/{c}',params=dict(POS=f'{m[0]:.5f},{m[1]:.5f}',SIZE=sz),timeout=(20,120))
    except requests.RequestException as e: return j,None,repr(e)[:60]
    if not r.ok: return j,None,str(r.status_code)
    f=re.findall(r'<FIELD[^>]*?(?:name|ID)="([^"]*)"',r.text); R=[re.findall(r'<TD>(.*?)</TD>|<TD/>',x,re.S) for x in re.findall(r'<TR>(.*?)</TR>',r.text,re.S)]; return j,f,R
hit={}
with ThreadPoolExecutor(3) as ex:
    for (t,c),f,R in ex.map(g,J):
        if f is None: print(c,t,'failed',R); continue
        d=set(re.findall(r'c4d_(\d{6}_\d{6})',str(R))); n=0
        for k in d:
            m=orb.Time(f'20{k[:2]}-{k[2:4]}-{k[4:6]}T{k[7:9]}:{k[9:11]}:{k[11:13]}').mjd
            if abs(m-t)<=st: hit.setdefault(k,set()).add(c)
        if t in (a0,a0+st*5): print(c,'%.0f'%t,'rows',len(R),'DECam exposures',len(d),'years',sorted({x[:2] for x in d}),f[:6] if not d else '')
print('near in time',{k:sorted(v) for k,v in sorted(hit.items())})
