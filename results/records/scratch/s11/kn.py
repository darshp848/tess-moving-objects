from env import *
from search import followup
S0=SC.parent; os.environ['SUPP']=str(S0/'sd/supp.json'); os.environ['ITF']=str(S0/'mpc/itf.txt.gz')
F=stack.Field(D,'fast'); h,S=pickle.load(open(SC/'orbit.pkl','rb'))
R=followup.known_step(F,h,S); json.dump(R,open(SC/'known.json','w'),default=float,indent=0)
for k,v in R.items():
    print('==',k); [print('  ',json.dumps(x,default=float)) for x in (v if isinstance(v,list) else [v])]
