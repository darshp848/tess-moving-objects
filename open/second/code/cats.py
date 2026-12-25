"""Gaia DR3, Pan-STARRS DR2 (MAST) and NSC DR2 (near sources only) around each place (Astro Data Lab TAP), saved as csv in scratch."""
import sys,os,subprocess,urllib.parse
from targets import T
W=sys.argv[1]; os.makedirs(W+"/cat",exist_ok=True)
def q(sql,f):
    if os.path.exists(f) and os.path.getsize(f)>200: return
    u="https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&MAXREC=60000&QUERY="+urllib.parse.quote(sql)
    subprocess.run(["curl","-s","-m","55","-A","python-client","-o",f,u])
for o,n,b,c,r,d in T:
    w=f"'t'=q3c_radial_query(ra,dec,{r},{d},0.32)"
    q(f"SELECT ra,dec,pmra,pmdec,ra_error,dec_error,pmra_error,phot_g_mean_mag,bp_rp,ruwe FROM gaia_dr3.gaia_source WHERE {w} AND phot_g_mean_mag<20.7",f"{W}/cat/{n}_gaia.csv")
    f=f"{W}/cat/{n}_ps1.csv"
    if not os.path.exists(f) or os.path.getsize(f)<200: subprocess.run(["curl","-s","-g","-m","55","-A","python-client","-o",f,f"https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv?ra={r}&dec={d}&radius=0.25&nDetections.gt=5&rMeanPSFMag.lt=20.5&rMeanPSFMag.gt=15&columns=%5BraMean,decMean,gMeanPSFMag,rMeanPSFMag,iMeanPSFMag,zMeanPSFMag,rMeanKronMag%5D&pagesize=20000"])
    q(f"SELECT ra,dec,gmag,rmag,imag,zmag,class_star,ndet,fwhm,mjd,deltamjd FROM nsc_dr2.object WHERE 't'=q3c_radial_query(ra,dec,{r},{d},0.003)",f"{W}/cat/{n}_near.csv")
    print(n,[sum(1 for _ in open(f"{W}/cat/{n}_{k}.csv")) if os.path.exists(f"{W}/cat/{n}_{k}.csv") else -1 for k in("gaia","ps1","near")],flush=True)
