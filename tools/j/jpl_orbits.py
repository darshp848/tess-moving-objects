import requests, json
for n,c in (('A',["a|RG|24|31","i|RG|23.5|26.3","q|RG|13|17"]),('B',["a|RG|45|90","i|RG|37|40","q|RG|25|30"])):
    r=requests.get('https://ssd-api.jpl.nasa.gov/sbdb_query.api',params=dict(fields='full_name,a,e,i,om,w,q,H,data_arc',**{'sb-cdata':json.dumps({"AND":c})}),timeout=40); j=r.json(); print(n,r.status_code,j.get('count')); [print('  ',q) for q in j.get('data',[])]
