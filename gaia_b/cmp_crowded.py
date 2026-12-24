"""Known objects in crowded boxes: A's tracks of the survey share against my links on the same reduced files.
Links that match nothing known are counted, never printed. usage: GAIA_WORK=work cmp_crowded.py ACODE work trackdir S out.json"""
import sys,os,glob,json,pickle,importlib.util,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import link as B
from tracklets import frame
from both import ok
from kcat import Known
from scan import ecl
A,W,TR,S,OUT=sys.argv[1:6];sys.path.append(A)
os.environ['NUMBA_CACHE_DIR']=''
sp=importlib.util.spec_from_file_location('alink',A+'/link.py')
import geom as M
K=Known(S+'/dl/kcat.npz')
g={k:np.memmap(f'{W}/idx/{k}.bin',t,'r') for k,t in(('tid',np.int64),('ra',np.float32),('dec',np.float32),('g',np.int16))};off=np.load(f'{W}/idx/off.npy');cache={}
def rows(t):
    o=[]
    for x in t:
        r=((int(x)>>17)*204800)//21600000000000
        for rr in (r,r-1,r+1):
            a,b=off[rr],off[rr+1]
            if a==b: continue
            if rr not in cache:
                if len(cache)>400: cache.clear()
                v=np.array(g['tid'][a:b]);q=np.argsort(v);cache[rr]=(v[q],q)
            v,q=cache[rr];i=np.searchsorted(v,x)
            if i<len(v) and v[i]==x: o.append(a+q[i]);break
        else: o.append(-1)
    return np.array(o)
T=[]
for f in sorted(glob.glob(TR+'/tracks_*.npz')):
    z=np.load(f)
    for i in range(len(z['n'])):
        t=z['tid'][i];T.append((int(z['n'][i]),float(z['chi'][i]/max(2*z['n'][i]-6,1)),float(z['s'][i]),t[t>0]))
T.sort(key=lambda a:-a[0]);used=set();res=[]
for n,c,s,t in T:
    q=set(t.tolist())
    if len(q&used)>=.5*len(q): continue
    used|=q;res.append((n,c,s,t))
print('A tracks',len(T),'after merging',len(res));box=dict(R1=(232,252,-10,2),R2=(262,274,-8,4),R3=(282,302,-10,4));out={}
P=[]
for n,c,s,t in res:
    r=rows(t);r=r[r>=0]
    if len(r)<4: continue
    ra,dec=g['ra'][r].astype(float),g['dec'][r].astype(float);jd=M.tid_time(g['tid'][r])+M.T0;l,b=ecl(ra,dec);P.append((n,c,s,jd,ra,dec,l,b,21-np.median(g['g'][r])/64))
for R,(l0,l1,b0,b1) in box.items():
    my=json.load(open(f'{S}/out/n{R}.json'));mine={x['name']:x for x in my['known']};a={};un=0
    for n,c,s,jd,ra,dec,l,b,G in P:
        m=((l-l0)%360<l1-l0)&(b>b0)&(b<b1)
        if m.sum()<4: continue
        v=B.nvis(jd[m],np.arange(m.sum()));good=v>=4 and m.sum()>=7 and c<2
        if not good: continue
        U,Ro=frame(dict(ra=ra,dec=dec,obs=np.zeros((len(ra),3))));e=M.gaia_pos(jd-M.T0);Ro=M._E@e.T;Ro=np.ascontiguousarray(Ro.T);k=np.argsort(jd)[np.linspace(0,len(jd)-1,min(5,len(jd))).astype(int)];nm,o,_=K.match(jd[k],np.ascontiguousarray(U[k]),Ro[k])
        if o<10: a[str(nm)]=dict(vis=v,n=int(m.sum()),G=round(float(G),2),r=None)
        else: un+=1
    out[R]=dict(A=len(a),B=len(mine),both=len(set(a)&set(mine)),A_unnamed=un,B_unnamed=my['unnamed'],onlyA={k:a[k] for k in set(a)-set(mine)},onlyB={k:mine[k] for k in set(mine)-set(a)});print(R,{k:out[R][k] for k in('A','B','both','A_unnamed','B_unnamed')});print('  only A',[(k,v['G'],v['vis'],v['n']) for k,v in out[R]['onlyA'].items()]);print('  only B',[(k,v['G'],v['vis'],v['n'],v['r']) for k,v in out[R]['onlyB'].items()])
json.dump(out,open(OUT,'w'),indent=0,default=float)
