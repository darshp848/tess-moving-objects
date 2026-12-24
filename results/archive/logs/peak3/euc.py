import requests,sys,csv,io
def tap(q,url='https://easidr.esac.esa.int/tap-server/tap/sync'):
    r=requests.post(url,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),headers={'User-Agent':'generic-client/1.0'},timeout=(15,200)); return r.status_code,r.text
if __name__=='__main__':
    for q in sys.argv[1:]: print(*tap(q)[:2])
