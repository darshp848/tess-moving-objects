import requests, json, csv, sys, time
F='full_name,kind,epoch,e,a,q,i,om,w,ma,tp,first_obs,last_obs,data_arc,condition_code,n_obs_used'
D={}
def ask(**k):
    for t in range(4):
        try:
            r=requests.get('https://ssd-api.jpl.nasa.gov/sbdb_query.api',params=dict(fields=F,**{'full-prec':'true'},**k),timeout=300); r.raise_for_status(); j=r.json(); print(k,j['count'],j.get('signature'),flush=True); return j
        except Exception as x: print(x); time.sleep(20)
for k in (dict([('sb-cdata',json.dumps({"OR":["a|GT|5.5","q|GT|4.5","e|GE|1"]}))]),dict([('sb-kind','c')])):
    j=ask(**k)
    for r in j['data']: D[r[0]]=r
w=csv.writer(open(sys.argv[1],'w')); w.writerow(F.split(',')); w.writerows(D.values()); print(len(D))
