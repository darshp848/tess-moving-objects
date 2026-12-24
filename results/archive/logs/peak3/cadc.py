import requests,sys,time
def q(s):
    for k in range(4):
        try:
            r=requests.get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync',params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=s),headers={'User-Agent':'generic-client/1.0'},timeout=(15,200))
            if r.status_code==200: return r.text
            print(r.status_code,r.text[:300])
        except Exception as e: print(type(e).__name__)
        time.sleep(4)
if __name__=='__main__': print(q(sys.argv[1])[:6000])
