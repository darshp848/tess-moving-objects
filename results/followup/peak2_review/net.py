import subprocess, time, urllib.parse
def get(url, params=None, timeout=90, tries=12, connect=4):
    """GET through curl (python TLS through the proxy stalls). Returns (status, bytes)."""
    if params: url = url + '?' + urllib.parse.urlencode(params)
    for tr in range(tries):
        try:
            p = subprocess.run(['curl', '-sSL', '--connect-timeout', str(connect), '-m', str(timeout), '-A', 'research-client/1.0', '-w', '\n%{http_code}', url], capture_output=True, timeout=timeout + 20)
            if p.returncode == 0:
                body, _, code = p.stdout.rpartition(b'\n'); code = int(code)
                if code == 200 or code in (400, 404): return code, body
                if code in (429, 500, 502, 503, 504): time.sleep(min(60, 8 * (tr + 1)))
        except Exception: pass
        time.sleep(0.3)
    return 0, b''
