"""Internet Archive'da telifi bitmiş ya da açık lisanslı filmlerin doğrudan oynatılabilen dosyasını bulur."""
import json, sys, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
H = {'User-Agent': 'ArpaciTV/1.0 (ev ici kullanim)'}
def al(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=30) as r: return json.loads(r.read())
def bul(q):
    ad, yil = q.rsplit('|', 1)
    try:
        s = al('https://archive.org/advancedsearch.php?' + urllib.parse.urlencode({'q': f'title:("{ad}") AND mediatype:(movies)' + (f' AND (year:({yil}) OR title:({yil}))' if yil else ''), 'fl[]': 'identifier,title,downloads,licenseurl', 'sort[]': 'downloads desc', 'rows': 4, 'output': 'json'}))['response']['docs']
        o = []
        for d in s:
            m = al('https://archive.org/metadata/' + d['identifier'])
            f = [x for x in m.get('files', []) if x['name'].lower().endswith('.mp4') and float(x.get('size', 0)) > 6e7]
            f.sort(key=lambda x: abs(float(x['size']) - 9e8))
            if f: o.append(f"{d['identifier']} | {d.get('downloads')} | {f[0].get('height')}p {float(f[0]['size'])/1e6:.0f}MB {f[0].get('length')}sn | {d.get('licenseurl','')} | {d['title'][:60]} | https://archive.org/download/{d['identifier']}/{urllib.parse.quote(f[0]['name'])}")
        return f'## {q}\n' + '\n'.join(o)
    except Exception as e: return f'## {q} HATA {e!r}'
with ThreadPoolExecutor(6) as p:
    for x in p.map(bul, sys.argv[1].split(';')): print(x, flush=True)
