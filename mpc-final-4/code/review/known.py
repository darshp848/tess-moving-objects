import requests,json,math
rows=[l.split('|') for l in open('TMOA35.psv') if l.startswith('|TMOA35')]
out=[]
def sx(v,sign=False):
    s='M' if v<0 else ''; v=abs(v); d=int(v); m=int((v-d)*60); sec=(v-d-m/60)*3600
    return '%s%02d-%02d-%05.2f'%(s,d,m,sec)
for r in [rows[4],rows[0]]:
    for hw in (0.05,0.5):
        t=r[5][:19].replace('T','_'); ra=float(r[6]); dec=float(r[7])
        try:
            j=requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api',params={'sb-kind':'a','mpc-code':r[4],'obs-time':t,'fov-ra-center':sx(ra/15),'fov-dec-center':sx(dec),'fov-ra-hwidth':hw,'fov-dec-hwidth':hw,'two-pass':'true','mag-required':'false'},headers={'User-Agent':'generic-research-client/1.0'},timeout=150).json()
            d=j.get('data_second_pass',[]); d=[] if isinstance(d,str) else d
            near=sorted(d,key=lambda x:float(x[5]))[:3]
            out.append(dict(time=t,stn=r[4],halfwidth_deg=hw,n_second_pass=len(d),nearest=[[x[0],x[5],x[6],x[7],x[8]] for x in near]))
        except Exception as e: out.append(dict(time=t,halfwidth_deg=hw,error=repr(e)[:100]))
        print(out[-1],flush=True); json.dump(out,open("known.json","w"),indent=1)
json.dump(out,open('known.json','w'),indent=1)
