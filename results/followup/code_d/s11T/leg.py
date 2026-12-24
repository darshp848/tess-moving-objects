from common import *
for c in sys.argv[2:]:
    try: a,w=f.ccd_image(c,'ls-dr11',D+'ccd'); print(c,a.shape,np.isfinite(a).mean().round(3),np.nanpercentile(a,[1,50,99]).round(3),w.wcs.crval,flush=True)
    except Exception as e: print(c,'fail',str(e)[:150])
