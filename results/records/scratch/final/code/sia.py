import sys,requests,io,warnings; warnings.filterwarnings('ignore')
from astropy.io.votable import parse_single_table
H={'User-Agent':'python-astro-client/1.0'}
def sia(coll,ra,de,size=0.02):
    r=requests.get(f'https://datalab.noirlab.edu/sia/{coll}',params=dict(POS=f'{ra},{de}',SIZE=f'{size},{size}',VERB=3),headers=H,timeout=(20,120)); r.raise_for_status()
    return parse_single_table(io.BytesIO(r.content),verify='ignore').to_table()
if __name__=='__main__':
    t=sia(sys.argv[1],float(sys.argv[2]),float(sys.argv[3])); print(len(t),t.colnames)
    for r in t: print({k:str(r[k])[:110] for k in t.colnames if k in('access_url','date_obs','mjd_obs','exptime','filter','proctype','prodtype','proposer','instrument','expnum','obs_publisher_did','telescope','access_estsize','obsid')})
