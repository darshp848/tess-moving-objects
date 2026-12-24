import sys,json,time; sys.path.insert(0,'/home/user/tess-moving-objects/results/archive/peak3'); import final,night
E=json.load(open('/home/user/tess-moving-objects/results/archive/peak3/places.json')); P='/tmp/claude-0/s/710951617327/scratchpad/p3/'; out={}
import glob
todo=[('2004-12-15',2453354.9608,'645'),('2010-02-21',2455249.117,'F51'),('2011-03-25',2455645.981,'F51'),('2012-03-14',2456000.892,'F51'),('2012-04-01',2456018.990,'F51'),('2014-05-05',2456782.777,'F51'),('2016-04-07',2457485.675,'809')]
for n,jd,s in todo:
    a,d,C,dm=night.place(jd,s); t=time.time()
    try: out[n]=final.sbid(a,d,jd,s)
    except Exception as e: out[n]=repr(e)[:200]
    print(n,round(time.time()-t),str(out[n])[:700],flush=True); json.dump(out,open(P+'sbid.json','w'))
