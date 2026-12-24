import requests, json
c=["a|RG|38|60","i|RG|27.3|29.5","q|RG|28|48"]
r=requests.get('https://ssd-api.jpl.nasa.gov/sbdb_query.api',params=dict(fields='full_name,a,e,i,om,w,q,H,data_arc',**{'sb-cdata':json.dumps({"AND":c})}),timeout=40); j=r.json(); print(j.get('count'))
for q in j['data']:
    print('  ',q) if abs((float(q[4])-28.49+180)%360-180)<12 else None
