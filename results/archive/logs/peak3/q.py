import requests,time
S=requests.Session(); S.headers['User-Agent']='generic-client/1.0'
def sql(q,rel='dr17'):
    for k in range(4):
        try:
            r=S.get(f'https://skyserver.sdss.org/{rel}/SkyServerWS/SearchTools/SqlSearch',params=dict(cmd=q,format='json'),timeout=(15,120)); 
            if r.status_code==200: return r.json()[0]['Rows']
            print(r.status_code,r.text[:400])
        except Exception as e: print(type(e).__name__)
        time.sleep(3*(k+1))
if __name__=='__main__':
    import sys; print(sql(sys.argv[1]))
