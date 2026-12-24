import sys,numpy as np; sys.argv=['x']; sys.path.insert(0,'/home/user/data/fu/review_s7/code')
src=open('/home/user/data/fu/review_s7/code/fit_b.py').read().split("allm=np.ones")[0]; exec(src)
m=np.ones(len(mjd),bool); m[4]=False; print(lab[4]); s1,c1,chi,_=sub(m,'all but 17 Oct 2018 g'); 
# corrected time for 10 Jan 2015
mjd[0]=57032.309276; s2,c2,chi2_,_=sub(np.ones(len(mjd),bool),'all 11 with the header time for 10 Jan 2015'); r=xy(s2); print('residual of 10 Jan 2015 with the header time: E %+.3f N %+.3f'%(-r[0,0],-r[0,1]))
