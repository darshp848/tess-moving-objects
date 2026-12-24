from common import *
for nm,ra,de in (('april',229.2955,-40.9599),('june',228.06,-40.762)):
    for sz in ('0.02',):
        t=A.get('https://datalab.noirlab.edu/sia/calibrated_all',dict(POS=f'{ra},{de}',SIZE=sz),timeout=120).text; fl=re.findall(r'<FIELD[^>]*?name="([^"]*)"',t); r=[dict(zip(fl,re.findall(r'<TD>(.*?)</TD>',x,re.S))) for x in re.findall(r'<TR>(.*?)</TR>',t,re.S)]
        for q in sorted(r,key=lambda q:q['date_obs']):
            if q['prodtype']=='image' and q['proctype']=='InstCal': w=re.search(r'siaRef=([^&]*?)\.fits.*?extn=(\d+)',q['access_url']); print(nm,q['date_obs'][:19],q['obs_bandpass'],w[1],w[2],q['exptime'],q['im_naxis'],q['fwhm'],q['magzero'])
    for lay in ('ls-dr10','ls-dr11','ls-dr11-south'):
        try: print(nm,lay,f.legacy_at(ra,de,lay))
        except Exception as e: print(nm,lay,str(e)[:100])
