"""p3_depth.py BAND LAYER CCD [CCD...] : 5 sigma point-source depth at the middle of each chip, tied to NSC DR2 stars."""
import p3_env, pix, sys, p3_phot as ph
for c in sys.argv[3:]:
    a, w, hd = pix.ccd(sys.argv[2], c); ra, de = map(float, w.all_pix2world(1000, 2000, 0))
    try: print(c, ph.phot(sys.argv[2], c, sys.argv[1], ra, de), flush=True)
    except Exception as e: print(c, 'failed', str(e)[:80], flush=True)
