import requests,json,time,sys; sys.path.insert(0,'/home/user/tess-moving-objects/results/archive/peak3'); import night,math
from astropy.time import Time
P='/tmp/claude-0/s/710951617327/scratchpad/p3/'; out={}
todo=[('2004-12-15',2453354.9608,'645'),('2010-02-21',2455249.117,'F51'),('2011-03-25',2455645.981,'F51'),('2012-03-14',2456000.892,'F51'),('2012-04-01',2456018.990,'F51'),('2014-05-05',2456782.777,'F51')]
f=lambda x: f'{int(x):02d}-{int(x*60%60):02d}-{x*3600%60:05.2f}'
for n,jd,s in todo:
    a,d,C,dm=night.place(jd,s)
    for lim in (None,24.0,23.5):
        p={'mpc-code':s,'obs-time':Time(jd,format='jd').strftime('%Y-%m-%d_%H:%M:%S'),'two-pass':'true','suppress-first-pass':'true','fov-ra-center':f(a/15),'fov-dec-center':f(d),'fov-ra-hwidth':.02,'fov-dec-hwidth':.02}
        if lim: p['vmag-lim']=lim
        t=time.time()
        try: r=requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api',params=p,timeout=(15,400)); j=r.json(); c=r.status_code
        except Exception as e: c=type(e).__name__; j={}
        print(n,lim,c,round(time.time()-t),j.get('message'),'n2',j.get('n_second_pass'),'n1',j.get('n_first_pass'),j.get('fields_second'),(j.get('data_second_pass') or [])[:6],flush=True)
        if c==200: out[n]=dict(vlim=lim,n=j.get('n_second_pass'),fields=j.get('fields_second'),data=j.get('data_second_pass')); json.dump(out,open(P+'sbid.json','w')); break
