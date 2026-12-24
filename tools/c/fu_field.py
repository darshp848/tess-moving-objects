"""Second-epoch run of one CCD: load, clean, fast search both ways, cuts and local S/N, no asteroid matching of every peak.
fu_field.py SECTOR CAM CCD x0 x1 y0 y1 v0 v1 OUT.json   (run in the pinned worktree)"""
import sys,json,shutil,numpy as np
sys.path.insert(0,'.')
from search import load,clean,stack,report,depth
from search.known import load_known
if __name__=='__main__':
    s,c,d=map(int,sys.argv[1:4]);b=list(map(float,sys.argv[4:10]));D=load.main(s,c,d);K=load_known(s,c,d)
    if not (D/'t_fast.json').exists(): clean.run(D,'fast')
    stack.run(D,'fast');dp=depth.run(D,'fast');dp.pop('all',None)
    R=report.summary(D,'fast',zmin=6.0,known=False)
    cnt={n:{str(t):sum(bool(h['good']) and h['z']>=t for h in H) for t in(6.5,7,7.5,8)} for n,H in R.items()}
    ib=lambda h:b[0]<h['x']<b[1] and b[2]<h['y']<b[3] and b[4]<np.hypot(h['vx'],h['vy'])<b[5]
    out=dict(sector=s,cam=c,ccd=d,box=b,count=cnt,depth=dp,in_box={n:[h for h in H if h['good'] and h['z']>=6 and ib(h)] for n,H in R.items()},peaks={n:[h for h in H if h['good'] and h['z']>=6.5] for n,H in R.items()})
    json.dump(out,open(sys.argv[10],'w'),default=float)
    print('COUNT',cnt,'depth',dp['sn'])
    for n in out['in_box']:
        for h in out['in_box'][n]: print('INBOX',n,{k:round(h[k],2) for k in('x','y','vx','vy','z','delta','d')},h['seg'])
    m=__import__('pathlib').Path('data/small')/D.name;m.mkdir(parents=True,exist_ok=True)
    for q in D.iterdir():
        if q.name.startswith('peaks') or q.suffix=='.json': shutil.copy(q,m)
    shutil.rmtree(D);print('FUDONE')
