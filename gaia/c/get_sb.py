import requests,json,pandas as pd,time
F='spkid,full_name,pdes,class,epoch,e,a,q,ad,i,om,w,ma,tp,H,G,M1,K1,condition_code,data_arc,first_obs,last_obs,n_obs_used,sigma_ma,sigma_a'
out=[]
for c in ('{"AND":["q|LT|30.5","ad|GT|5.45"]}','{"AND":["q|LT|30.5","e|GE|1"]}'):
    r=requests.get('https://ssd-api.jpl.nasa.gov/sbdb_query.api',params={'fields':F,'sb-cdata':c,'full-prec':'true'},timeout=120).json()
    d=pd.DataFrame(r['data'],columns=r['fields']);print(len(d));out.append(d)
d=pd.concat(out).drop_duplicates('spkid');d.to_csv('sb/sbdb.csv',index=False)
print(len(d),d['class'].value_counts())
