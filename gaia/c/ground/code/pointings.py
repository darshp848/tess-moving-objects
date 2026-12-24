"""Input: https://www.minorplanetcenter.net/iau/data/skycov.tgz unpacked to dl/x (349 MB, deleted after use).
MPC sky-coverage files -> nights per 1-deg cell, by station, year and stated limiting magnitude.
Output npz: cnt[code,year,thr,dec180,ra360] = number of nights with a field whose stated limit >= thr."""
import os,re,sys,collections,numpy as np
B='/home/user/w/ground/dl/x/skycov'
CODES='CSS 703 G96 E12 F51 F52 T05 T08 M22 W68 R17 691 SPACEWATCH V00 I52 926 704 I41 W84'.split()
MERGE={'CSS':'703'}
YRS=list(range(2010,2027)); THR=[19.0,19.5,20.0,20.5,21.0]
out=[c for c in CODES if c!='CSS']; ix={c:i for i,c in enumerate(out)}
cnt=np.zeros((len(out),len(YRS),len(THR),180,360),np.uint16)
files=collections.defaultdict(list)
for c in CODES:
    for d in (f'{B}/{c}',f'{B}/skycov/{c}'):
        if os.path.isdir(d):
            for f in os.listdir(d):
                m=re.match(r'^(\d{4})(\d{3})\.DAT$',f)
                if m and int(m[1]) in YRS: files[(MERGE.get(c,c),int(m[1]),int(m[2]))].append(f'{d}/{f}')
lim=collections.defaultdict(collections.Counter); nfile=collections.Counter()
print(len(files),'station-nights',flush=True)
for n,((c,y,doy),fs) in enumerate(sorted(files.items())):
    best={}
    for f in fs:
        for l in open(f,errors='ignore'):
            p=l.split()
            if len(p)<9: continue
            try: v=[float(x) for x in p[:9]]
            except ValueError: continue
            k=tuple(round(x,3) for x in v[:8])
            if v[8]>best.get(k,0): best[k]=v[8]
    if not best: continue
    a=np.full((180,360),0,np.float32)
    for k,m in best.items():
        r=np.degrees([k[0],k[2],k[4],k[6]]); d=np.degrees([k[1],k[3],k[5],k[7]])
        r=(r-r[0]+180)%360-180+r[0]
        rm=np.sort(r); r0=(rm[0]+rm[1])/2; r1=(rm[2]+rm[3])/2
        j0=int(np.ceil(d.min()+90-.5)); j1=int(np.floor(d.max()+90-.5))
        i0=int(np.ceil(r0-.5)); i1=int(np.floor(r1-.5))
        if j1<j0 or i1<i0 or i1-i0>120: continue
        ii=np.arange(i0,i1+1)%360; jj=np.arange(max(j0,0),min(j1,179)+1)
        s=np.ix_(jj,ii); a[s]=np.maximum(a[s],m)
        lim[c][round(m,1)]+=1
    nfile[(c,y)]+=1
    for t,T in enumerate(THR): cnt[ix[c],y-2010,t]+=(a>=T)
    if n%3000==0: print(n,c,y,flush=True)
np.savez_compressed('/home/user/w/ground/pointings.npz',cnt=cnt,codes=out,years=YRS,thr=THR)
for c in out:
    L=lim[c]; 
    if not L: continue
    x=np.repeat(list(L),list(L.values())); print(c,'fields',len(x),'limit 5/50/95%',np.percentile(x,[5,50,95]),'nights/yr',[nfile[(c,y)] for y in YRS])
