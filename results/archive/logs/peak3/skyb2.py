import requests,json,sys,time; sys.path.insert(0,'/home/user/tess-moving-objects/results/archive/peak3'); import night
out={}; T=[('2004-12-15',2453354.9608,'645'),('2010-02-21',2455249.117,'F51'),('2011-03-25',2455645.981,'F51'),('2012-03-14',2456000.892,'F51'),('2012-04-01',2456018.990,'F51'),('2014-05-05',2456782.777,'F51'),('2016-04-07',2457485.675,'809'),('2020-06-12',2459012.8886,'Q63')]
for k in range(12):
    for n,jd,s in T:
        if n in out: continue
        a,d,C,dm=night.place(jd,s)
        try:
            r=requests.get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php',params={'-ep':jd,'-ra':a,'-dec':d,'-rd':.3,'-mime':'json','-observer':s,'-output':'basic','-filter':0},timeout=60)
            if r.status_code==204: out[n]=dict(status=204,n=0); print(time.strftime('%H:%M:%S'),n,'204 nothing within 0.3 deg',flush=True)
            elif r.status_code==200 and isinstance(r.json(),list):
                j=r.json(); import math
                L=[(x.get('Name'),x.get('Class'),x.get('VMag (mag)'),x.get('Center-to-body angular distance (arcsec)') or x.get('d (arcsec)')) for x in j]; out[n]=dict(status=200,n=len(j),rows=L); print(time.strftime('%H:%M:%S'),n,len(j),sorted(L,key=lambda q:float(q[3] or 9e9))[:4],list(j[0])[:12] if k==0 else '',flush=True)
            else: print(time.strftime('%H:%M:%S'),n,r.status_code,r.text[:160].replace('\n',' '),flush=True)
        except Exception as e: print(time.strftime('%H:%M:%S'),n,type(e).__name__,flush=True)
        json.dump(out,open('skybot.json','w')); time.sleep(3)
    if len(out)==len(T): break
    time.sleep(20)
