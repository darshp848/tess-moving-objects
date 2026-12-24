import gzip,pickle,sys,re,numpy as np
S=sys.argv[1]; sys.path.insert(0,S); sys.path.insert(0,'/home/user/tess-moving-objects')
exec(open(S+'/an.py').read().replace("pickle.load(open(sys.argv[1],'rb'))","pickle.load(open(S+'/recs.pkl','rb'))").split("for mode in")[0])
M={}
raw=gzip.open('/home/user/tess_cache/known/MPCORB.DAT.gz','rt',errors='ignore')
for l in raw:
    if len(l)<194: continue
    M[re.sub(r'\s+',' ',l[166:194].strip())]=(l[105:106].strip(),l[117:122].strip(),l[123:126].strip(),l[127:136].strip(),l[194:202].strip(), float(l[59:68] or 0), l[8:13].strip())
def info(n):
    m=M.get(n)
    return 'comet/none' if not m else f"U={m[0]} nobs={m[1]} opp={m[2]} arc={m[3]} last={m[4]} i={m[5]:.0f} H={m[6]}"
rows2=[x for x in rows if x['o']['V']<22]
def cls(x):
    m=M.get(x['o']['name'])
    if not m: return 'comet/none'
    opp=int(m[2] or 0)
    if opp>=2: return 'multi-opposition'
    return 'one opposition'
for mode in ('fast','slow'):
    for c in ('multi-opposition','one opposition','comet/none'):
        q=[x for x in rows2 if x['k'][3]==mode and cls(x)==c]
        print(mode,c,'listed',sum(any(h['good'] and h['z']>=7.5 for h in x['hs']) for x in q),'of',len(q))
for x in sorted(rows2,key=lambda x:x['o']['V']):
    if x['o']['V']<21.45 and not any(h['good'] and h['z']>=7.5 for h in x['hs']): print(x['k'][0],x['k'][2],x['k'][3],x['o']['name'],x['o']['V'],'|',info(x['o']['name']))
