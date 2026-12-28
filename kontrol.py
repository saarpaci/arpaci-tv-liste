"""Listedeki her yayını açıp gerçekten canlı mı diye bakar: liste ilerliyor mu, görüntü parçası iniyor mu."""
import json, re, sys, time, urllib.request, urllib.parse, datetime
from concurrent.futures import ThreadPoolExecutor
UA = {'User-Agent': 'Mozilla/5.0 (Linux; Android 12; TV) AppleWebKit/537.36 Chrome/120 Safari/537.36'}

def al(u, n=300000):
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=15) as r:
        return r.read(n), r.geturl()

def medya(u):
    m, son = al(u); m = m.decode('utf-8', 'ignore')
    if '#EXTM3U' not in m: return None, None, 'liste değil'
    v = re.findall(r'#EXT-X-STREAM-INF:([^\n]*)\n+([^#\n][^\n]*)', m)
    boy = ''
    if v:
        v.sort(key=lambda x: int((re.search(r'[:,]?BANDWIDTH=(\d+)', x[0]) or [0, 0])[1]))
        boy = (re.search(r'RESOLUTION=(\S+?)(,|$)', v[-1][0]) or ['', ''])[1]
        u = urllib.parse.urljoin(son, v[-1][1].strip()); m, son = al(u); m = m.decode('utf-8', 'ignore')
    return m, son, boy

def bak(kv):
    ad, u = kv
    try:
        m, son, boy = medya(u)
        if m is None: return ad, 'BOZUK', boy, u
        p = [l for l in m.splitlines() if l and l[0] != '#']
        if not p: return ad, 'BOŞ', boy, u
        t = re.findall(r'PROGRAM-DATE-TIME:(\S+)', m); eski = ''
        if t:
            d = datetime.datetime.fromisoformat(t[-1].replace('Z', '+00:00')[:19])
            s = (datetime.datetime.utcnow() - d).total_seconds()
            if s > 86400: eski = f'{s/86400:.0f} gün önce donmuş'
        try: b, _ = al(urllib.parse.urljoin(son, p[-1]), 2000)
        except Exception as e: return ad, 'PARÇA YOK', f'{e} {eski}', u
        time.sleep(14)
        m2 = al(son)[0].decode('utf-8', 'ignore'); p2 = [l for l in m2.splitlines() if l and l[0] != '#']
        if p2 == p: return ad, 'DONMUŞ', eski, u
        return ad, 'canlı', boy, u
    except Exception as e: return ad, 'AÇILMADI', str(e)[:80], u

k = json.load(open('kanallar.json', encoding='utf-8')); is_ = {}
for g in k['gruplar']:
    for x in g['kanallar']:
        for i, u in enumerate(x['kaynak']): is_[f"{g['ad']} / {x['ad']} [{i+1}]"] = u
for p in ('ada', 'arda'):
    for x in k[p]:
        for i, u in enumerate(x['kaynak']): is_[f"{p} / {x['ad']} [{i+1}]"] = u
try: is_.update({'aday / ' + a: u for a, u in json.load(open('adaylar.json', encoding='utf-8')).items()})
except FileNotFoundError: pass
with ThreadPoolExecutor(24) as h: s = list(h.map(bak, is_.items()))
for a, d, n, u in sorted(s, key=lambda x: (x[1] == 'canlı', x[0])): print(f'{d:10} | {a} | {n}')
