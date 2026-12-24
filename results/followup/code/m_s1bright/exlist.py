"""NOIRLab Astro Data Archive: all instcal image exposures whose centre is within 1.3 deg of a place, in a date range. No pixels."""
import sys, json, requests, time
U='https://astroarchive.noirlab.edu/api/adv_search/find/?limit=5000&offset=0'
def find(ra,de,d0,d1,half=1.3,proc='instcal',prod='image'):
    import math
    dr=half/math.cos(math.radians(de))
    q={"outfields":["md5sum","archive_filename","original_filename","instrument","telescope","proc_type","prod_type","ifilter","exposure","dateobs_center","ra_center","dec_center","proposal","caldat","obs_type","release_date","url"],
       "search":[["dateobs_center",d0,d1],["ra_center",ra-dr,ra+dr],["dec_center",de-half,de+half],["proc_type",proc],["prod_type",prod]]}
    for k in range(4):
        try:
            r=requests.post(U,json=q,timeout=(10,90),headers={'User-Agent':'python-requests'})
            if r.ok: return r.json()[1:]
            print(r.status_code,r.text[:300]); 
        except requests.RequestException as e: print(type(e).__name__)
        time.sleep(3*(k+1))
    return None
if __name__=='__main__':
    a=find(329.41,-40.79,sys.argv[1],sys.argv[2],float(sys.argv[3])); print(len(a) if a is not None else None)
    for r in sorted(a,key=lambda r:r['dateobs_center']): print(r['dateobs_center'][:19],r['instrument'],r['telescope'],str(r['ifilter'])[:10],r['exposure'],round(r['ra_center'],3),round(r['dec_center'],3),r['proposal'],r['archive_filename'].split('/')[-1],r['release_date'])
