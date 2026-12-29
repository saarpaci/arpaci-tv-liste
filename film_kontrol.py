"""filmler.json: YouTube filmi gömülü oynatmaya açık mı, dosya filmler açılıyor mu?"""
import json, urllib.request, concurrent.futures as c
def ac(u, **b): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0', **b}), timeout=40)
def bak(f):
    o = []
    if f.get('yt'):
        try: o.append('yt tamam: ' + json.load(ac(f"https://www.youtube.com/oembed?format=json&url=https://www.youtube.com/watch?v={f['yt']}"))['author_name'])
        except Exception as e: o.append(f'YT HATA {e}')
    if f.get('mp4'):
        try:
            r = ac(f['mp4'], Range='bytes=0-65535'); b = r.read(65536)
            o.append(f"mp4 {'tamam' if b[4:8] == b'ftyp' else 'HATA biçim'} {r.status} {int((r.headers.get('Content-Range') or '/0').split('/')[1]) // 1048576} MB, moov başta: {b'moov' in b}")
        except Exception as e: o.append(f'MP4 HATA {e}')
    for k in ('genis', 'afis'):
        if f.get(k):
            try: ac(f[k]).read(500)
            except Exception as e: o.append(f'RESIM HATA {k} {e}')
    return f"{f['ad']:32} | " + ' | '.join(o)
with c.ThreadPoolExecutor(5) as p:
    for s in p.map(bak, json.load(open('filmler.json', encoding='utf-8'))['filmler']): print(s, flush=True)
