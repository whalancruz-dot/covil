import os,json,time,urllib.request,concurrent.futures as F,gzip,io,collections
from PIL import Image
K=os.environ['KEY'];os.makedirs('/tmp/a',exist_ok=True);err=collections.Counter()
def um(l):
    i,t=l.split()
    for n in range(7):
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request(f'https://apis.roblox.com/asset-delivery-api/v1/assetId/{i}',headers={'x-api-key':K}),timeout=30))
            b=urllib.request.urlopen(r['location'],timeout=60).read()
            if b[:2]==b'\x1f\x8b': b=gzip.decompress(b)
            if t=='c':
                im=Image.open(io.BytesIO(b)).convert('RGB');im.thumbnail((512,512));im.save(f'/tmp/a/{i}.jpg',quality=85)
            else: open(f'/tmp/a/{i}.mesh','wb').write(b)
            return 1
        except Exception as e:
            err[str(e)[:60]]+=1;time.sleep(3*(n+1))
    return 0
L=open('lista.txt').read().split('\n')
with F.ThreadPoolExecutor(6) as p: ok=sum(p.map(um,L))
open('resultado.txt','w').write(f'PUXOU {ok}/{len(L)} erros={dict(err)}\n')
