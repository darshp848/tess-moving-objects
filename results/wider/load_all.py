import subprocess, json, pickle, re, sys
from pathlib import Path
ROOT='/home/user/tess-moving-objects'; G=lambda *a: subprocess.run(['git',*a],capture_output=True,text=True,cwd=ROOT).stdout
brs=['origin/lead']+[b for b in G('for-each-ref','--format=%(refname:short)','refs/remotes/origin').split() if b!='origin/lead' and b!='origin']
recs={}
for b in brs:
    for f in G('ls-tree','-r','--name-only',b,'results').split():
        p=Path(f)
        if not (p.name.startswith('s0') and p.suffix=='.json' and p.parent.name.startswith('part-')): continue
        r=json.loads(G('show',f'{b}:{f}'))
        if not isinstance(r,dict) or 'count' not in r: continue
        k=(r['sector'],r['cam'],r['ccd'],r['mode'])
        g='epoch2' if 'epoch2' in f else 'gates' if 'gates' in f else 'mask' if 'mask' in f else 'survey'
        if k in recs or g=='mask': continue
        recs[k]=(g,b,f,r)
pickle.dump(recs,open(sys.argv[1],'wb'))
print(len(recs), {g:sum(v[0]==g for v in recs.values()) for g in ('survey','gates','epoch2')})
