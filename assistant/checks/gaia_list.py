"""List Gaia DR4 bulk folders and add up the on-board detection files. Reads listings only, no data files."""
import re, sys, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
B = 'https://gaia-dr4.eu-1.cdn77-storage.com/'


def page(prefix, token=None, delim=True):
    q = {'list-type': '2', 'prefix': prefix, 'max-keys': '1000'}
    if delim: q['delimiter'] = '/'
    if token: q['continuation-token'] = token
    r = urllib.request.Request(B + '?' + urllib.parse.urlencode(q), headers={'User-Agent': 'Mozilla/5.0'})
    return urllib.request.urlopen(r, timeout=40).read().decode()


def dirs(prefix):
    return [x for x in re.findall(r'<CommonPrefixes><Prefix>([^<]+)', page(prefix)) if x != prefix]


for d in ('Gaia/gdr4/Auxiliary/', 'Gaia/gdr4/Solar_system/'):
    print(d)
    for x in dirs(d): print('   ', x)

for d in dirs('Gaia/gdr4/Auxiliary/') + dirs('Gaia/gdr4/Solar_system/'):
    if not re.search('onboard.*af|on.?board.*xp|Onboard.*Af', d, re.I): continue
    tok, n, size, first = None, 0, 0, []
    while True:
        s = page(d, tok, False)
        k = re.findall(r'<Key>([^<]+)</Key>.*?<Size>(\d+)</Size>', s, re.S)
        n += len(k); size += sum(int(b) for _, b in k)
        if len(first) < 4: first += k[:4]
        last = k[-1] if k else None
        t = re.search(r'<NextContinuationToken>([^<]+)', s)
        if not t: break
        tok = t.group(1).replace('&amp;', '&')
    print(d, n, 'files', round(size / 1e9, 1), 'GB'); print('   first', first, 'last', last)
