import requests
H={'User-Agent':'python-astro-client/1.0'}
for n in ['c4d_210325_061841_ori.fits.fz','c4d_210325_061841_ooi_i_v1.fits.fz','c4d_240401_041621_ooi_i_v1.fits.fz','c4d_250601_032153_ori.fits.fz','c4d_170316_070319_ooi_z_ls9.fits.fz','c4d_170316_070319_ori.fits.fz']:
    r=requests.get('https://datalab.noirlab.edu/svc/cutout',params=dict(col='',siaRef=n,extn=1,POS='197,24',SIZE='0.02,0.02'),headers=H,timeout=(20,100)); print(n,r.status_code,len(r.content),r.content[:200])
