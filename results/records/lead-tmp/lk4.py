import sys;src=open('/tmp/lk.py').read().split("a=tr(")[0];exec(src)
a=tr('s0019_1_4','slow',71.9,1900.3);c=tr('s0073_1_3','slow',1917.7,1536.9);b=tr('s0059_1_4','slow',717.9,1544.3)
f=lambda r:({k:round(float(r[k]),4) for k in ('chi2','dof','prob','r','a','e','i','q')},link.verdict(r))
print('19+73',f(link.fit([a,c])));print('19+59',f(link.fit([a,b])));print('59+73',f(link.fit([b,c])));print('all',f(link.fit([a,b,c])))
