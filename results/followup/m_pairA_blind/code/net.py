import requests,time,os,re,threading
_s=threading.Semaphore(2)
def get(u,params=None,timeout=60,tries=5):
    for i in range(tries):
        with _s:
            try:
                r=requests.get(u,params=params,timeout=timeout,headers={'User-Agent':'python-requests image-check'})
                if r.status_code==200: return r
                e=r.status_code
                if e in(403,407,404): raise RuntimeError(f'{e} {u}')
            except requests.RequestException as x: e=x
        time.sleep(3*2**i)
    raise RuntimeError(f'failed {u} {e}')
