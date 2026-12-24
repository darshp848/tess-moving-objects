"""lay_run.py observations.psv out.json engine [guess.json]: layup's own fit; objects it could not start are fitted again from a rough orbit if one is given."""
import sys,json,numpy as np
from layup.orbitfit import orbitfit
from layup.utilities.file_io import CSVDataReader
def out(r,how): return {str(q['provID']):dict(how=how,x=[float(q[k]) for k in('x','y','z','xdot','ydot','zdot')],C=[float(q[f'cov_{i}_{j}']) for i in range(6) for j in range(6)],ep=float(q['epochMJD_TDB'])+2400000.5,chi2=float(q['csq']),flag=int(q['flag'])) for q in r}
if __name__=='__main__':
    d=CSVDataReader(sys.argv[1],'psv',primary_id_column_name='provID').read_rows(); kw=dict(num_workers=1,primary_id_column_name='provID',weight_data='supplied',engine=sys.argv[3]); r=orbitfit(d,None,**kw); R=out(r,'auto'); json.dump(R,open(sys.argv[2],'w')); bad=[k for k,v in R.items() if v['flag']]; print('auto failed',len(bad),bad,flush=True)
    if len(sys.argv)>4 and bad:
        G=json.load(open(sys.argv[4])); g=np.concatenate([r[r['provID']==k] for k in bad]); 
        for q in g:
            s=G[str(q['provID'])]
            for a,b in zip(('x','y','z','xdot','ydot','zdot'),s['x']): q[a]=b
            q['epochMJD_TDB']=s['ep']-2400000.5; q['flag']=0; q['FORMAT']='BCART_EQ'
            for i in range(6):
                for j in range(6): q[f'cov_{i}_{j}']=float(i==j)*1e-6
        for k in bad:
            try: R.update(out(orbitfit(d[d['provID']==k],None,initial_guess=g[g['provID']==k],**kw),'started'))
            except Exception as e: print(k,repr(e)[:200])
        print('still failed',[k for k,v in R.items() if v['flag']],flush=True)
    json.dump(R,open(sys.argv[2],'w'))
