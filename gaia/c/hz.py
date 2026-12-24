import pandas as pd,requests,time,os,sys
d=pd.read_csv('sb/sel0.csv',low_memory=False);d=d[d.rmin.notna()]
d['V']=d[['Vbest','Vtot']].min(axis=1)
com=d.M1.notna()|d.full_name.str.contains('/|^ *[0-9]+P',regex=True)&d.H.isna()
d['g']=1;d.loc[com,'g']=2;d.loc[d['class']=='TJN','g']=3
d=d[((d.g==1)&(d.V<22.0))|((d.g==2)&(d.V<21.8))|((d.g==3)&(d.V<21.4)&(d.rmin<99))].sort_values(['g','V'])
if len(sys.argv)>1:print(d.groupby('g').size());sys.exit()
s=requests.Session()
for r in d.itertuples():
    f=f'hz/{r.spkid}.txt'
    if os.path.exists(f):continue
    for k in range(5):
        try:
            x=s.get('https://ssd.jpl.nasa.gov/api/horizons.api',params=dict(format='text',COMMAND=f"'DES={r.spkid};{'CAP;' if r.g==2 else ''}'",OBJ_DATA='NO',MAKE_EPHEM='YES',EPHEM_TYPE='OBSERVER',CENTER="'500@-139479'",START_TIME="'2014-07-20'",STOP_TIME="'2020-01-25'",STEP_SIZE="'1d'",QUANTITIES="'1,9,19,20,24,36'",ANG_FORMAT='DEG',CSV_FORMAT='YES',EXTRA_PREC='YES',TIME_TYPE='TT'),timeout=60)
            if x.status_code==200:break
        except requests.RequestException:pass
        time.sleep(5*(k+1))
    else:print('FAIL',r.spkid,flush=True);continue
    if '$$SOE' in x.text:open(f,'w').write(x.text)
    else:print('NOEPH',r.spkid,r.full_name,x.text[:200].replace('\n',' '),flush=True)
print('done')
