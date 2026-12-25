"""JPL sb_ident for a few nights: jplq.py OUT.json fast|all INDEX...  fast: distant objects and comets within 1 deg, control Eris; all: every asteroid in a box of 3.3 arcmin half width."""
import sys,json,time,os
S=os.environ['S']; OUTF,MODE,*IDX=sys.argv[1:]; sys.argv=['x',S+'/known/'+os.environ.get('ORBF','o.json'),S+'/known/'+os.environ.get('POSF','pos.json'),OUTF,'jpl']
exec(open(S+'/known/code/services.py').read().split('\nnights = {}')[0].replace('TMO = 200','TMO = 560'))
P=A['A36']['positions']; HZ=json.load(open(S+'/known/work/'+os.environ.get('HZF','hz.json')))
for i in map(int,IDX):
    p=P[i]; d=p['utc_mid']; u,s,ra,de=d,p['stn'],p['ra_deg'],p['dec_deg']; h=HZ['A36 '+d]; R=res['nights'].setdefault(d,{}); e=h['136199 Eris']; b=h['81298']
    J=(('control_eris',(e[0],e[1],.05,{'sb-class':'TNO,CEN'})),('tno_cen_1deg',(ra,de,1,{'sb-class':'TNO,CEN'})),('comets_1deg',(ra,de,1,{'sb-kind':'c'}))) if MODE=='fast' else (('all_ast',(ra,de,.055,{'sb-kind':'a'})),)
    for n,a in J:
        t=time.time()
        try: x=jpl(u,s,a[0],a[1],a[2],d+' '+n,two=True,**a[3])
        except Exception as q: x=None; res['log'].append(f'{d} {n}: {q!r}'[:300])
        R[n]=None if x is None else dict(n=x['n'],warning=x['warning'],objects=[(q['name'],q['sep'],q['rate_ra'],q['rate_dec'],q['mag']) for q in x['objects'][:6]]); save(); print(d,n,round(time.time()-t),R[n],flush=True)
print('DONE',res['log'])
