"""How far was 2017 OF201 (found by a search of DECaLS images) from P4, and are its reported positions on images of the P4 nights?"""
import requests,json,os,numpy as np,core
S=os.environ['S']; r=requests.get('https://data.minorplanetcenter.net/api/get-obs',json={'desigs':['2017 OF201'],'output_format':['OBS80']},headers={'User-Agent':'research-client'},timeout=60); t=r.json()[0].get('OBS80') or ''; open(S+'/known/work/of201.txt','w').write(t)
o=json.load(open(S+'/known/o.json'))['A36']; X=np.array(o['state'])
from obs80 import jdn
for l in t.splitlines():
    if len(l)<80 or l[77:80]!='W84': continue
    f=lambda a:float(a); jd=jdn(int(l[15:19]),int(l[20:22]),int(float(l[23:32])))-.5+float(l[23:32])%1; ra=15*(f(l[32:34])+f(l[35:37])/60+f(l[38:44])/3600); s=-1 if l[44]=='-' else 1; de=s*(f(l[45:47])+f(l[48:50])/60+f(l[51:56])/3600)
    d=core.look(X,o['epoch'],core.utc2tdb(np.array([jd])),core.ground(np.array([jd]),'W84'),core.P,core.MASS)[0]; d/=np.linalg.norm(d); print(l[14:32],l[65:77],round(ra,3),round(de,3),'P4 is',round(float(np.degrees(np.linalg.norm(d-core.unit(ra,de)))),2),'deg away')
