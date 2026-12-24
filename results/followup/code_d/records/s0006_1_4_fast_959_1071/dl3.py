import sys,re,json; sys.path[:0]=['/home/user/fu/tools/b']
import archives as A
s=A.get('https://datalab.noirlab.edu/sia/calibrated_all',dict(POS='86.0,11.6',SIZE='1.0'),timeout=110).text
fl=re.findall(r'<FIELD[^>]*name="([^"]*)"',s); R=[dict(zip(fl,(v.replace('&amp;','&') for v in re.findall(r'<TD>(.*?)</TD>',q,re.S)))) for q in re.findall(r'<TR>(.*?)</TR>',s,re.S)]
json.dump(R,open('sia.json','w')); print(len(R))
import collections
print(collections.Counter(re.search(r'siaRef=([^&]*)',r['access_url'])[1] for r in R if '_ooi_' in r['access_url']))
for r in R:
    if '_ooi_' in r['access_url'] and '1901' in r['access_url'][60:110]: print(re.search(r'siaRef=(\S{17})',r['access_url'])[1],re.search(r'extn=(\d+)',r['access_url'])[1],r['s_ra'],r['s_dec'],r['im_naxis'],r['exptime'],r['magzero'],r['seeing'],r['mjd_obs'],r['object'],r['project_code'])
