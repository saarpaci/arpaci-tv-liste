"""Önizleme için küçük görselleri toplar."""
import subprocess,sys,json,base64,io,time,urllib.request
subprocess.run([sys.executable,'-m','pip','install','-q','--break-system-packages','pillow'],check=True)
import site,importlib; sys.path.append(site.getusersitepackages()); importlib.invalidate_caches()
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
def al(u):
    a=[u]+([u.replace('hq720','hqdefault').replace('maxresdefault','hqdefault')] if 'ytimg' in u else [u,u])
    for i,x in enumerate(a):
        try:
            if 'wikimedia' in x: time.sleep(1.2 if not i else 6)
            r=urllib.request.urlopen(urllib.request.Request(x,headers={'User-Agent':'ArpaciTV-onizleme/1.0 (kisisel; github.com/saarpaci)'}),timeout=25).read()
            m=Image.open(io.BytesIO(r)); s=m.mode in('RGBA','P','LA'); m=m.convert('RGBA' if s else 'RGB')
            if 'hqdefault' in x: m=m.crop((0,45,480,315))
            m.thumbnail((560,420)); b=io.BytesIO()
            if s: z=Image.new('RGB',m.size,'#241850'); z.paste(m,mask=m.split()[3]); m=z
            m.save(b,'JPEG',quality=72,optimize=True); return u,base64.b64encode(b.getvalue()).decode()
        except Exception as e: h=repr(e)[:80]
    return u,'! '+h
U=json.load(open('url.json')); W=[u for u in U if 'wikimedia' in u]
with ThreadPoolExecutor(12) as p: o=dict(p.map(al,[u for u in U if u not in W]))
for u in W: o[u]=al(u)[1]
json.dump(o,open('aday.json','w'))
