from common import *
C,S=cloud(1500,-420,420); r,b=f.cadc_list(C,240); print('CADC',len(r),'bad',b)
for x in r: print(x['archive'],x['image'],x['instrument'],x['filt'],round(x['day'],2),x['exptime'],x['share'],x['public'])
