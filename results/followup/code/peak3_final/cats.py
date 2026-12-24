# catalogues for each field: Gaia DR3 from ESA, and Legacy DR10 PSF stars from NOIRLab Data Lab
import json,os,requests,time
from tap import tap
J=json.load(open('/home/user/tess-moving-objects/results/followup/peak3_astrometry_v2.json'))['observations']
for o in J:
    if o['obscode']!='W84': continue
    k=o['image'][4:]; r,d=o['ra_deg'],o['dec_deg']
    f=f'../dat/gaia_{k}.json'
    if not os.path.exists(f):
        q=f"SELECT source_id,ra,dec,ra_error,dec_error,pmra,pmdec,pmra_error,pmdec_error,parallax,ruwe,phot_g_mean_mag,bp_rp,astrometric_params_solved,duplicated_source,non_single_star FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({r:.4f},{d:.4f},0.33))"
        for n in range(4):
            try: L=tap(q,'https://gea.esac.esa.int/tap-server/tap/sync',120); break
            except Exception as e: print(repr(e)[:200]); time.sleep(5)
        json.dump(L,open(f,'w')); print(k,'gaia',len(L),flush=True)
    f=f'../dat/ls_{k}.json'
    if not os.path.exists(f):
        c=.33
        q=f"SELECT ra,dec,type,flux_g,flux_r,flux_i,flux_z,flux_ivar_g,flux_ivar_r,flux_ivar_i,flux_ivar_z,fracflux_g,fracflux_r,fracflux_i,fracflux_z,anymask_g,anymask_r,anymask_i,anymask_z,gaia_phot_g_mean_mag FROM ls_dr10.tractor WHERE ra BETWEEN {r-c/.9:.4f} AND {r+c/.9:.4f} AND dec BETWEEN {d-c:.4f} AND {d+c:.4f} AND type='PSF' AND flux_r>5"
        for n in range(3):
            try: L=tap(q,t=150); json.dump(L,open(f,'w')); print(k,'ls',len(L),flush=True); break
            except Exception as e: print(repr(e)[:200]); time.sleep(5)
