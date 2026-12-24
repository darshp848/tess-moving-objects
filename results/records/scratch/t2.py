import sys,json,pickle,os,time; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import orbit
os.nice(5); d=os.path.dirname(__file__); w=sys.argv[1]; h,S=pickle.load(open(f'{d}/{w}.pkl','rb'))
V=float(sys.argv[2]) if len(sys.argv)>2 else None
if w=='rg':
    orbit.horizons_check(S,'341275',[20,21,25,26,32,33,43,44,45,46,47,59,60,71,86,98]) if len(sys.argv)<4 else 0
R=orbit.predict(S,V=V); json.dump(R,open(f'{d}/{w}_pred.json','w'))
