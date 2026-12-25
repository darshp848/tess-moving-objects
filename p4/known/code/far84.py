"""Distant objects (a over 25 au) that have W84 positions on the nights of P4, and all their positions."""
import json,os,gzip,core
S=os.environ['S']; O={}; N={'2015 08 29','2015 10 29','2016 08 11','2017 07 21','2017 07 25','2017 08 21','2017 08 22','2024 08 26'}; L={}
for f in ('MPCORB.DAT.gz','DAILY.DAT'):
    for l in (gzip.open(core.DL/'mpc'/f,'rt',encoding='latin1') if f.endswith('gz') else open(core.DL/'mpc'/f,encoding='latin1')):
        try:
            if len(l)>160 and float(l[92:103])>25: O[l[:7]]=(l[166:194].strip(),round(float(l[92:103]),1),l[107:116].strip(),l[117:136].strip())
        except ValueError: pass
for l in open(S+'/known/work/w84.txt',encoding='latin1'):
    if l[5:12] in O and l[15:25] in N: L.setdefault(l[5:12],[]).append(l.rstrip())
for k,v in L.items(): print(O[k],len(v),v[0][14:32],v[0][32:56],v[0][65:80],v[-1][14:32],v[-1][72:77],'first seen here' if any(x[12]=='*' for x in v) else '')
json.dump([dict(name=O[k][0],a=O[k][1],n=len(v),nights=sorted({x[15:25] for x in v}),discovery_here=any(x[12]=='*' for x in v)) for k,v in L.items()],open(S+'/known/work/far84.json','w'),indent=1)
