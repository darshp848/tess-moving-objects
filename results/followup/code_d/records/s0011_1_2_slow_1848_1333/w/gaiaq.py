from common import *; import requests
for n,ra,de,R_ in [(a.split(',')[0],*map(float,a.split(',')[1:])) for a in sys.argv[1:]]:
    ok=0
    for url,q in (('https://gea.esac.esa.int/tap-server/tap/sync',f"SELECT ra,dec,pmra,pmdec,phot_g_mean_mag,bp_rp FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{de},{R_}))"),('https://datalab.noirlab.edu/tap/sync',f"SELECT ra,dec,pmra,pmdec,phot_g_mean_mag,bp_rp FROM gaia_dr3.gaia_source WHERE ra BETWEEN {ra-1.3*R_} AND {ra+1.3*R_} AND dec BETWEEN {de-R_} AND {de+R_}"),('https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync',f"SELECT RA_ICRS,DE_ICRS,pmRA,pmDE,Gmag,\"BP-RP\" FROM \"I/355/gaiadr3\" WHERE 1=CONTAINS(POINT('ICRS',RA_ICRS,DE_ICRS),CIRCLE('ICRS',{ra},{de},{R_}))")):
        try:
            r=requests.get(url,params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),timeout=(10,35)); 
            if r.ok and not r.text.lstrip().startswith('<') and r.text.count('\n')>100: open(D+f'gaia_{n}.csv','w').write(r.text); print(n,url[:30],r.text.count('\n'),r.text[:60]); break
            print(n,url[:30],r.status_code,r.text[:100].replace('\n',' '))
        except Exception as e: print(n,url[:30],str(e)[:80])
