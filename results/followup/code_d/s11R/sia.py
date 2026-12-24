"""Data Lab SIA list at a place: names, times, filters only."""
import sys,re,json; sys.path[:0]=['/home/user/tess-moving-objects/tools/b']
import archives as A
def sia(ra,de):
    s=A.get('https://datalab.noirlab.edu/sia/calibrated_all',dict(POS=f'{ra:.6f},{de:.6f}',SIZE='0.01'),timeout=120).text; f=re.findall(r'<FIELD[^>]*name="([^"]*)"',s)
    return [dict(zip(f,(v.replace('&amp;','&') for v in re.findall(r'<TD>(.*?)</TD>',t,re.S)))) for t in re.findall(r'<TR>(.*?)</TR>',s,re.S)]
if __name__=='__main__':
    for ra,de in ((219.0351,-37.5382),(219.0070,-37.5356)):
        R=sia(ra,de); print(ra,de,len(R)); r0=R[0]; print({k:str(v)[:80] for k,v in r0.items()})
        for q in R:
            if '1904' in q.get('access_url','') and '190427' in q['access_url']: print(q.get('proctype'),q.get('prodtype'),q.get('exptime'),q.get('obs_bandpass'),q['access_url'][:260])
