import lsq,requests,re
P0=(14.79742,-5.38391)
print(lsq.q('ls_near.csv',f"SELECT ra,dec,type,mag_g,mag_r,mag_i,mag_z,snr_g,snr_r,snr_i,snr_z,nobs_g,nobs_r,nobs_i,nobs_z,shape_r,rchisq_r,rchisq_g,rchisq_z,fracflux_r FROM ls_dr10.tractor WHERE ra BETWEEN {P0[0]-.0025} AND {P0[0]+.0025} AND dec BETWEEN {P0[1]-.002} AND {P0[1]+.002}"))
t=requests.get('https://www.legacysurvey.org/viewer/exposures/',params=dict(ra=P0[0]+1.09/3600,dec=P0[1]+2.71/3600,layer='ls-dr10'),timeout=60).text; print(re.findall(r'(decam-\d+-\w+)\.xhtml.*?(c4d_\d{6}_\d{6}_\w+)',t))
