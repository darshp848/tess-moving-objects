import requests,json,math,sys
sys.path.insert(0,'/home/user/tess-moving-objects')
d=json.load(open('jpl_a.json'))
f=d['fields_second']; R=[(math.hypot(float(x[7]),float(x[8])),x) for x in d['data_second_pass']]; R.sort(key=lambda t:t[0]); print('slowest in 0.6 deg'); [print(round(a,1),x) for a,x in R[:4]]
base={'mpc-code':'500','obs-time':'2019-05-06_20:07:26','fov-ra-center':'14-05-04','fov-dec-center':'M30-05-12','fov-ra-hwidth':'8','fov-dec-hwidth':'8','two-pass':'true','suppress-first-pass':'true','mag-required':'false'}
for n,k in (('comets',{'sb-kind':'c','vmag-lim':'45'}),('far',{'sb-class':'TNO,CEN,TJN,HYP,PAA,HYA','vmag-lim':'28'}),('retro',{'sb-cdata1':'x'})):
  if n=='retro': continue
  r=requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api',params={**base,**k},timeout=600); j=r.json(); print(n,j.get('error') or j.get('warning') or j.get('message'),j.get('n_second_pass'))
  L=[(float(x[5].replace('E','e')),x) for x in j.get('data_second_pass',[])]; L.sort(key=lambda t:t[0])
  for s,x in L[:25]: print(round(s/3600,2),x[0],x[6:],)
