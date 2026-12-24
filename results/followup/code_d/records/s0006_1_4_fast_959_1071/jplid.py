import requests,json
def sx(ra,de):
    h=ra/15; H=int(h); m=(h-H)*60; M=int(m); s=(m-M)*60; D=int(de); q=(de-D)*60; Q=int(q); return f'{H:02}-{M:02}-{s:05.2f}',f'{D:02}-{Q:02}-{(q-Q)*60:04.1f}'
for jd in (58495.11553,):
    a,b=sx(85.995,11.637); r=requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api',params={'mpc-code':'W84','obs-time':f'{jd+2400000.5:.5f}','fov-ra-center':a,'fov-dec-center':b,'fov-ra-hwidth':.16,'fov-dec-hwidth':.09,'vmag-lim':23.5,'two-pass':'true','suppress-first-pass':'true'},timeout=100).json(); print(jd,r.get('fields_second'),r.get('n_second_pass'),r.get('message') or r.get('error')); [print(x) for x in (r.get('data_second_pass') or [])[:30]]
