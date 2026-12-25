"""Gaia DR3 from the ESA archive and Pan-STARRS DR2 for object U (Astro Data Lab did not answer)."""
import sys,subprocess,os; from targets import T; from concurrent.futures import ThreadPoolExecutor
W=sys.argv[1]
def go(t):
    o,n,b,c,r,d=t; f=f"{W}/cat/{n}_gaia.csv"; g=f"{W}/cat/{n}_ps1.csv"
    if not os.path.exists(f) or os.path.getsize(f)<9000:
        subprocess.run(["curl","-s","-m","50","-o",f,"-G","https://gea.esac.esa.int/tap-server/tap/sync","-d","REQUEST=doQuery","-d","LANG=ADQL","-d","FORMAT=csv","--data-urlencode",f"QUERY=SELECT TOP 20000 ra,dec,pmra,pmdec,ra_error,dec_error,pmra_error,phot_g_mean_mag,bp_rp,ruwe FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({r},{d},0.32)) AND phot_g_mean_mag<20.7"])
    if not os.path.exists(g) or os.path.getsize(g)<9000:
        subprocess.run(["curl","-s","-g","-m","50","-o",g,f"https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv?ra={r}&dec={d}&radius=0.25&nDetections.gt=5&rMeanPSFMag.lt=20.5&rMeanPSFMag.gt=15&columns=%5BraMean,decMean,gMeanPSFMag,rMeanPSFMag,iMeanPSFMag,zMeanPSFMag,rMeanKronMag%5D&pagesize=20000"])
    print(n,[os.path.getsize(x) if os.path.exists(x) else -1 for x in(f,g)],flush=True)
with ThreadPoolExecutor(2) as p: list(p.map(go,[t for t in T if t[0]=="U"]))
