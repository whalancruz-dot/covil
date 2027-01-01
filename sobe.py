import os,json,time,urllib.request,urllib.error,uuid,subprocess,base64
K=os.environ['KEY'];out={}
def req(u,d=None,h={}):
    r=urllib.request.Request(u,data=d,headers={'x-api-key':K,**h})
    try:
        x=urllib.request.urlopen(r,timeout=90);return x.status,x.read()
    except urllib.error.HTTPError as e:return e.code,e.read()
s,b=0,b''
try: b=urllib.request.urlopen('https://games.roblox.com/v1/games?universeIds=10794065119',timeout=30).read()
except Exception as e: b=str(e).encode()
try: dono=json.loads(b)['data'][0]['creator']
except Exception: dono={};out['dono_erro']=b[:200].decode('utf8','replace')
out['dono']=dono
os.makedirs('/tmp/s',exist_ok=True)
for id in open('pedido_subir.txt').read().split()[1:]:
    img=id.startswith('brilho_')
    if img: open(f'/tmp/s/{id}.glb','wb').write(open(f'modelos/{id}.png','rb').read())
    else: subprocess.run(['openssl','enc','-d','-aes-256-cbc','-pbkdf2','-pass','env:CODIGO','-in',f'modelos/{id}.enc','-out',f'/tmp/s/{id}.glb'],check=True)
    meta={'assetType':'Image' if img else 'Model','displayName':'covil_'+id,'description':'Covil dos Ovos','creationContext':{'creator':{'userId':str(dono.get('id'))}}}
    bd=uuid.uuid4().hex;f=open(f'/tmp/s/{id}.glb','rb').read()
    body=(f'--{bd}\r\nContent-Disposition: form-data; name="request"\r\n\r\n{json.dumps(meta)}\r\n--{bd}\r\nContent-Disposition: form-data; name="fileContent"; filename="{id}.{"png" if img else "glb"}"\r\nContent-Type: {"image/png" if img else "model/gltf-binary"}\r\n\r\n').encode()+f+f'\r\n--{bd}--\r\n'.encode()
    s,b=req('https://apis.roblox.com/assets/v1/assets',body,{'Content-Type':'multipart/form-data; boundary='+bd})
    r={'http':s,'resp':b[:400].decode('utf8','replace')};out[id]=r
    if s!=200: continue
    op=json.loads(b)['path']
    for _ in range(40):
        time.sleep(4);s,b=req('https://apis.roblox.com/assets/v1/'+op);j=json.loads(b) if s==200 else {}
        if j.get('done'):break
    r['op']=b[:600].decode('utf8','replace')
    a=(j.get('response') or {}).get('assetId')
    if not a: continue
    r['asset']=a
    if img: continue
    for _ in range(10):
        s,b=req(f'https://apis.roblox.com/asset-delivery-api/v1/assetId/{a}')
        if s==200 and b'location' in b:
            d=urllib.request.urlopen(json.loads(b)['location'],timeout=60).read()
            if d[:2]==b'\x1f\x8b':
                import gzip;d=gzip.decompress(d)
            r['rbxm']=base64.b64encode(d).decode();break
        r['entrega']=b[:300].decode('utf8','replace');time.sleep(5)
json.dump(out,open('/tmp/subiu.json','w'))
