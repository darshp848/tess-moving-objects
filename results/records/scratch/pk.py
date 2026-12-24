import json,subprocess,re,csv,sys,io
sh=lambda *a:subprocess.run(a,capture_output=True,text=True).stdout
bs=[b for b in sh('git','for-each-ref','refs/remotes/origin','--format=%(refname:short)').split() if 'HEAD' not in b and b!='origin']
seen={}
for b in bs:
    for l in sh('git','ls-tree','-r',b).splitlines():
        m,p=l.split('\t'); o=m.split()[2]
        if re.search(r'results/part-[^/]+/s\d{4}_\d_\d(_slow)?\.json$',p) and o not in seen: seen[o]=(b,p)
rows={}
for o,(b,p) in seen.items():
    try: d=json.loads(sh('git','cat-file','blob',o))
    except Exception as e: print('bad',b,p,file=sys.stderr); continue
    pk=d.get('peaks')
    if isinstance(pk,dict): items=[(k,x) for k,v in pk.items() for x in v]
    else: items=[(None,x) for x in pk or []]
    f=re.search(r's(\d{4})_(\d)_(\d)(_slow)?',p); fld=f"S{int(f[1])} {f[2]}-{f[3]}"; mode='slow' if f[4] else 'fast'
    if not rows: print(json.dumps(items[:1],default=str)[:900],file=sys.stderr)
    for k,x in items: rows.setdefault((fld,mode),[]).append((k,x,b,p))
json.dump({f"{a}|{m}":v for (a,m),v in rows.items()},open(sys.argv[1],'w'))
print(len(seen),len(rows))
