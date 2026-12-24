import sys,pickle,numpy as np,requests,io,csv,json; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import orbit,known
S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
TAP='https://gea.esac.esa.int/tap-server/tap/sync'
def q(s,t=110):
    r=requests.post(TAP,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=s),timeout=(10,t)); return r.status_code,r.text
print(q("select column_name,datatype,description from tap_schema.columns where table_name='gaiadr4.onboard_detection_af_xp'")[1][:3000])
print(q("select top 5 * from gaiadr4.onboard_detection_af_xp where 1=contains(point(ra_low_precision,dec_low_precision),circle(77.05,44.47,0.02))"))
