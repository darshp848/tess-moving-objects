import sys,glob,json,os
S='.'
sys.path.insert(0,S+'/second'); import A19 as M
out={}
fs=sorted(os.path.basename(f)[:-11] for f in glob.glob(S+'/img/*.image.fits'))
fs.sort(key=lambda c:'-S13' not in c)
for c in fs:
    try: out[c]=M.run(f'x {c} g 0 0',edgecal=True)
    except Exception as e: print(c,'ERR',repr(e)[:100]); continue
    for r in out[c]: print(c,*[round(v,3) for v in r],flush=True)
    json.dump(out,open(S+'/second/A19_edgecal.json','w'))
