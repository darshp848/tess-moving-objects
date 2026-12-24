import pandas as pd,re,json
from net import get
d=pd.read_csv('places.csv'); out={}
for k,g in d.groupby('image'):
    ra,de=(g.ra_deg.min()+g.ra_deg.max())/2,(g.dec_deg.min()+g.dec_deg.max())/2
    for lay in('ls-dr10','ls-dr11','ls-dr11-south','ls-dr11-early'):
        try: t=get('https://www.legacysurvey.org/viewer/exposures/',dict(ra=f'{ra:.5f}',dec=f'{de:.5f}',layer=lay),tries=2).text
        except Exception as e: print(k,lay,repr(e)[:90]); continue
        L=sorted(set(re.findall(r'/viewer/ccd/[\w-]+/(decam-\d+-\w+)\.xhtml.*?(c4d_\d{6}_\d{6})',t))); me=[l for l in L if l[1]==k]
        print(k,lay,len(L),me,flush=True)
        if me: open(f'exp_{k}.html','w').write(t); out[k]=dict(ra=ra,de=de,L=L,layer=lay); break
json.dump(out,open('lists.json','w'))
