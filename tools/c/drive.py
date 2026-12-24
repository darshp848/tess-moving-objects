"""Survey driver, worker C: claim, run, copy, push. Pipeline code runs unchanged from the pinned worktree.
drive.py FIELDS.csv [stop file: /home/user/work/STOP]"""
import csv,subprocess as sp,sys,time,datetime as dt,shutil,io
from pathlib import Path
R=Path('/home/user/tess-moving-objects');W=Path('/home/user/work');L=W/'lead'
TR="\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01T1ZLNDNdJujHMsR1Mb8hXA"
now=lambda:dt.datetime.now(dt.timezone.utc)
def git(*a,check=True): return sp.run(['git','-C',str(R),*a],capture_output=True,text=True,check=check,timeout=120).stdout
def push(msg,*paths):
    sp.run(['git','-C',str(R),'add',*paths]);sp.run(['git','-C',str(R),'commit','-qm',msg+TR,'--',*paths],capture_output=True)
    for k in range(4):
        if sp.run(['git','-C',str(R),'push','-q','origin','survey-c'],timeout=120).returncode==0:return
        time.sleep(2**(k+1))
def claimed(txt): return {tuple(int(r[k]) for k in('sector','cam','ccd')) for r in csv.DictReader(io.StringIO(txt))} if txt.strip() else set()
C=R/'CLAIMS-C.csv'
if not C.exists(): C.write_text('sector,cam,ccd,time_utc\n')
rows=[r for r in csv.DictReader(open(sys.argv[1])) if r['part']=='C']
stop=dt.datetime(2026,12,24,18,15,tzinfo=dt.timezone.utc);fails=0
for r in rows:
    k=tuple(int(r[x]) for x in('sector','cam','ccd'));name='s%04d_%d_%d'%k;out=R/'results/part-c'/(name+'.json')
    if out.exists():continue
    if now()>=stop or (W/'STOP').exists() or fails>=3:print('STOPPING',now(),fails,flush=True);break
    # light queue of checks, run alone between two fields
    for q in sorted((W/'queue').glob('*.sh')):
        print('CHECK',q.name,now().strftime('%H:%M'),flush=True)
        with open(q.with_suffix('.log'),'w') as f:
            try: sp.run(['bash',str(q)],stdout=f,stderr=sp.STDOUT,timeout=1500)
            except sp.TimeoutExpired: print('CHECK TIMEOUT',q.name,flush=True)
        q.rename(q.with_suffix('.done'))
    git('fetch','-q','origin',check=False)
    who=[b for b in 'bdehjmnpqrstuvw' if any(l.startswith('%d,%d,%d,'%k) for l in git('show',f'origin/survey-{b}:CLAIMS-{b.upper()}.csv',check=False).split('\n'))]
    if who or ('s%04d_%d_%d.json'%k) in git('ls-tree','-r','origin/lead','--name-only','results',check=False):print('skip, claimed by',who,k,flush=True);continue
    if k not in claimed(C.read_text()):
        with open(C,'a') as f:f.write('%d,%d,%d,'%k+now().strftime('%Y-%m-%dT%H:%M')+'\n')
        push('Claim '+name,'CLAIMS-C.csv')
    t=time.time();print('START',name,now().strftime('%H:%M'),flush=True)
    with open(W/f'{name}.log','a') as f:
        rc=sp.run([sys.executable,'-u','-m','search.field',*map(str,k),'c'],cwd=L,stdout=f,stderr=sp.STDOUT).returncode
    src=L/'results/part-c'
    if rc or not (src/(name+'.json')).exists():
        fails+=1;print('FAILED',name,rc,flush=True);continue
    fails=0;out.parent.mkdir(parents=True,exist_ok=True)
    for p in src.glob(name+'*'):
        if p.stat().st_size<1e6: shutil.copy(p,out.parent)
        else: print('TOO BIG',p,flush=True)
    push('Field '+name+' finished','results/part-c')
    print('DONE',name,round((time.time()-t)/60,1),'min',' || '.join(l.strip()[:330] for l in open(W/f'{name}.log') if l.startswith(('FIELD','  PEAK'))),flush=True)
print('DRIVER END',flush=True)
