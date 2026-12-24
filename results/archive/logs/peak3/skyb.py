import requests,json,sys; sys.path.insert(0,'/home/user/tess-moving-objects/results/archive/peak3'); import night
out={}
for n,jd,s in [('2004-12-15',2453354.9608,'645'),('2010-02-21',2455249.117,'F51'),('2011-03-25',2455645.981,'F51'),('2012-03-14',2456000.892,'F51'),('2012-04-01',2456018.990,'F51'),('2014-05-05',2456782.777,'F51'),('2016-04-07',2457485.675,'809'),('2020-06-12',2459012.8886,'Q63')]:
    a,d,C,dm=night.place(jd,s)
    try: r=requests.get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php',params={'-ep':jd,'-ra':a,'-dec':d,'-rd':.1,'-mime':'json','-observer':s,'-output':'basic','-filter':0},timeout=60); print(n,r.status_code,r.text[:500].replace('\n',' ')); out[n]=r.text[:3000]
    except Exception as e: print(n,repr(e)[:150])
json.dump(out,open('skybot.json','w'))
