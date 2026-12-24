import requests,time,sys
B='https://gea.esac.esa.int/tap-server/tap/async'
def job(s,wait=600):
    r=requests.post(B,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',PHASE='RUN',QUERY=s),allow_redirects=False,timeout=(10,90)); j=r.headers.get('location'); print(r.status_code,j,flush=True)
    if not j: return r.text[-400:]
    t=time.time(); p=''
    while time.time()-t<wait:
        try: p=requests.get(j+'/phase',timeout=(10,60)).text.strip()
        except requests.RequestException as e: p=type(e).__name__
        if p in('COMPLETED','ERROR','ABORTED'): break
        time.sleep(6)
    print(p,round(time.time()-t),'s',flush=True)
    return requests.get(j+('/results/result' if p=='COMPLETED' else '/error'),timeout=(10,120)).text if p in('COMPLETED','ERROR') else p
if __name__=='__main__': print(job("select transit_id,g_mag,ra_low_precision,dec_low_precision from gaiadr4.onboard_detection_af_xp where ra_low_precision between 77.04 and 77.06 and dec_low_precision between 44.465 and 44.478",int(sys.argv[1]))[:600])
