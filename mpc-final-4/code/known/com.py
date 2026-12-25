import os,sys
src=open(os.path.dirname(os.path.abspath(__file__))+'/jplq.py').read().split('\nP={}')[0].replace("/jpl.json","/jplcom.json"); exec(src)
d='2016-09-01T02:05:05.278Z'; h=horizons('DES=67P;CAP',d,'W84'); print(h,res['log'][-1:]); x=jpl(d,'W84',h[0],h[1],.05,'com',two=True,**{'sb-kind':'c'}); print(x and [(o['name'],o['sep']) for o in x['objects']])
