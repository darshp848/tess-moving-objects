import requests
n=0
for cl in ('TNO','CEN','HYP','PAA','AST'):
    J=requests.get('https://ssd-api.jpl.nasa.gov/sbdb_query.api',timeout=120,params={'fields':'full_name,epoch,e,a,i,om,w,ma,H,data_arc,first_obs,last_obs','sb-class':cl}).json()
    for r in J.get('data',[]):
        n+=1
        try: e,a,i,om,w=map(float,r[2:7])
        except TypeError: continue
        if abs(i-15.634)<1 and abs((om-99.65+180)%360-180)<4: print(cl,r)
print('JPL orbits checked',n)
