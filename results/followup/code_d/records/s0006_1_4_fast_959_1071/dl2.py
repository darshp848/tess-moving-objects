import sys,re,json; sys.path[:0]=['/home/user/fu/tools/b']
import archives as A
for ra,de in ((86.01249,11.59571),(85.96221,11.60628)):
  for sz in ('0.01','0.05','0.25'):
    s=A.get('https://datalab.noirlab.edu/sia/calibrated_all',dict(POS=f'{ra:.5f},{de:.5f}',SIZE=sz),timeout=90).text
    fl=re.findall(r'<FIELD[^>]*name="([^"]*)"',s); R=[dict(zip(fl,(v.replace('&amp;','&') for v in re.findall(r'<TD>(.*?)</TD>',q,re.S)))) for q in re.findall(r'<TR>(.*?)</TR>',s,re.S)]
    print(ra,sz,len(R),[re.sub(r'.*siaRef=([^&]*).*?(extn=\d+)?.*',r'\1 \2',r.get('access_url','')) for r in R][:20])
if R: print(json.dumps({k:v for k,v in R[0].items()},indent=0)[:2500])
