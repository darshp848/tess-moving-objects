import sys; sys.argv=['x','j21.npy']
from pred import *
import requests,re
for lab,m in (('c4d_191008_042805',58764.1862+45/86400),('c4d_191009_030209',58765.1265+45/86400)):
    p,e=at(m,'decam'); print(lab,p.round(5),e.round(2))
    for i in range(4):
        try: t=requests.get('https://datalab.noirlab.edu/sia/calibrated_all',params=dict(POS=f'{p[0]:.5f},{p[1]:.5f}',SIZE='0.03'),timeout=(15,100)).text; break
        except requests.RequestException: t=''
    print(sorted({r for r in re.findall(r'siaRef=([^&]*)&',t) if '1910' in r or '1909' in r or '1911' in r}))
    try: t=requests.get('https://www.legacysurvey.org/viewer/exposures/',params=dict(ra=p[0],dec=p[1],layer='ls-dr10'),timeout=60).text; print(sorted(set(re.findall(r'(decam-\d+-\w+)\.xhtml.*?(c4d_\d{6}_\d{6})',t)))[:40])
    except Exception as x: print(x)
