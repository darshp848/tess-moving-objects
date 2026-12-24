import requests,io,numpy as np
def gaia(ra,de,r=.45,lo=8.5,hi=12.5):
    q=f'SELECT ra,dec,pmra,pmdec,phot_rp_mean_mag FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT({ra},{de}),CIRCLE(ra,dec,{r})) AND phot_rp_mean_mag BETWEEN {lo} AND {hi}'
    import time
    for k in range(6):
        t=requests.post('https://gea.esac.esa.int/tap-server/tap/sync',data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),timeout=(10,180)).text
        if t.startswith('ra,dec'): break
        print('retry',t[-200:]); time.sleep(4)
    return np.genfromtxt(io.StringIO(t),delimiter=',',skip_header=1,filling_values=0.).reshape(-1,5)
