"""Data Lab SIA list (no pixels) at some places. sialist.py COLLECTION RA DEC [RA DEC ...]"""
import sys,requests,io,json,warnings; warnings.filterwarnings('ignore')
from astropy.io.votable import parse_single_table
c=sys.argv[1]; v=list(map(float,sys.argv[2:])); out={}
for ra,de in zip(v[::2],v[1::2]):
    r=requests.get(f'https://datalab.noirlab.edu/sia/{c}',params=dict(POS=f'{ra},{de}',SIZE='0.01',VERB='3'),timeout=(10,120),headers={'User-Agent':'python-requests'})
    try: t=parse_single_table(io.BytesIO(r.content)).to_table()
    except Exception as e: print(ra,de,r.status_code,r.text[:300]); continue
    if not out: print(t.colnames)
    print(ra,de,len(t))
    for q in t: out[str(q['archive_filename'] if 'archive_filename' in t.colnames else q['access_url'])]={k:str(q[k]) for k in t.colnames}
json.dump(list(out.values()),open(f'/home/user/s1bright_data/out/sia_{c}.json','w'),indent=0)
