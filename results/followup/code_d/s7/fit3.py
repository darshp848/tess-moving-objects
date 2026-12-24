from fit2 import *
P3=[(58070.248366,120.456674,3.416761,.2),(58070.251476,120.456568,3.416795,.25)]+P2
if __name__=='__main__':
    o,data=fit(P3,True,n=6,starts=pickle.load(open(D+'fit2.pkl','rb'))[1]); s=report(o[0],data,8); pickle.dump((o[0],s),open(D+'fit3.pkl','wb')); o1,d1=fit(P3,False,n=3,starts=s); report(o1[0],d1,8)
