# baixa as texturas originais, cola so o olho novo e sobe o resultado
import os,json,time,re,io,gzip,uuid,subprocess,urllib.request,urllib.error,concurrent.futures as F
K=os.environ['KEY'];P='/tmp/pac';O='/tmp/org';S='/tmp/sai'
for d in(P,O,S):os.makedirs(d,exist_ok=True)
subprocess.run('openssl enc -d -aes-256-cbc -pbkdf2 -pass env:CODIGO -in olhos/pac.enc | tar -C /tmp/pac -xJ',shell=True,check=True)
M=json.load(open(P+'/mapa.json'))
pede=open('pedido_olhos.txt').read().split()[1:]
ids=[i for i in M if not pede or i in pede]
def req(u,d=None,h={}):
    try:
        x=urllib.request.urlopen(urllib.request.Request(u,data=d,headers={'x-api-key':K,**h}),timeout=90);return x.status,x.read()
    except urllib.error.HTTPError as e:return e.code,e.read()
    except Exception as e:return 0,str(e).encode()
def baixa(u):
    n=re.search(r'(\d+)$',u).group(1)
    for k in range(7):
        s,b=req(f'https://apis.roblox.com/asset-delivery-api/v1/assetId/{n}')
        try:
            b=urllib.request.urlopen(json.loads(b)['location'],timeout=60).read()
            if b[:2]==b'\x1f\x8b':b=gzip.decompress(b)
            open(f'{O}/{n}.png','wb').write(b);return 1
        except Exception:time.sleep(3*(k+1))
    return 0
L={M[i][k] for i in ids for k in('textura_antiga','luz_antiga') if M[i].get(k)}
with F.ThreadPoolExecutor(6) as p:print('baixou',sum(p.map(baixa,L)),len(L))
print(subprocess.run(['python3',P+'/aplica_remendo.py',P+'/mapa.json',O,S]+ids,capture_output=True,text=True).stdout[-3000:])
def sobe(f):
    nm=f[:-4];meta={'assetType':'Image','displayName':('covil_o_'+nm)[:48],'description':'Covil dos Ovos','creationContext':{'creator':{'userId':'5521042955'}}}
    b0=open(f'{S}/{f}','rb').read()
    for t in range(6):
        bd=uuid.uuid4().hex
        body=(f'--{bd}\r\nContent-Disposition: form-data; name="request"\r\n\r\n{json.dumps(meta)}\r\n--{bd}\r\nContent-Disposition: form-data; name="fileContent"; filename="{f}"\r\nContent-Type: image/png\r\n\r\n').encode()+b0+f'\r\n--{bd}--\r\n'.encode()
        s,b=req('https://apis.roblox.com/assets/v1/assets',body,{'Content-Type':'multipart/form-data; boundary='+bd})
        if s==200:break
        time.sleep(15*(t+1))
    if s!=200:return nm,{'erro':b[:200].decode('utf8','replace')}
    op=json.loads(b)['path'];j={}
    for _ in range(60):
        time.sleep(4);s,b=req('https://apis.roblox.com/assets/v1/'+op);j=json.loads(b) if s==200 else {}
        if j.get('done'):break
    r=j.get('response') or {}
    return nm,{'asset':r.get('assetId'),'mod':(r.get('moderationResult') or {}).get('moderationState')}
with F.ThreadPoolExecutor(5) as p:out=dict(p.map(sobe,sorted(os.listdir(S))))
json.dump(out,open('/tmp/olhos.json','w'))
from PIL import Image
am=sorted(x for x in os.listdir(S) if x.startswith('cor_'))[:16];W=Image.new('RGB',(1024,1024))
for k,f in enumerate(am):
    im=Image.open(f'{S}/{f}');print(f,im.size);W.paste(im.resize((256,256)),(k%4*256,k//4*256))
W.save('/tmp/folha.jpg')
