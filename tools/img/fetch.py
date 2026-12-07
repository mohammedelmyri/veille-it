import sys, re, os, io, html, urllib.request, urllib.parse
from PIL import Image
UA={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36','Accept-Language':'fr,en;q=0.8'}
def get(u,t=20):
    return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=t).read()
def og(u):
    h=get(u).decode('utf-8','ignore')
    for p in [r'<meta[^>]+property=["\']og:image(?::secure_url)?["\'][^>]+content=["\']([^"\']+)',r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image',r'<meta[^>]+name=["\']twitter:image["\'][^>]+content=["\']([^"\']+)']:
        m=re.search(p,h,re.I)
        if m: return urllib.parse.urljoin(u,html.unescape(m.group(1)))
out=sys.argv[2]; os.makedirs(out,exist_ok=True); ok=0; log=[]
for line in open(sys.argv[1]):
    p=line.split()
    if len(p)<3: continue
    i,art,img=p[0],p[1],p[2]
    try:
        if img=='-': img=og(art)
        if not img: log.append(f'{i} noimg'); continue
        im=Image.open(io.BytesIO(get(img))).convert('RGB')
        if im.width<300: log.append(f'{i} small'); continue
        W,H=800,450; r=max(W/im.width,H/im.height)
        im=im.resize((round(im.width*r),round(im.height*r)),Image.LANCZOS)
        l=(im.width-W)//2; t=(im.height-H)//2; im=im.crop((l,t,l+W,t+H))
        im.save(f'{out}/{i}.webp','WEBP',quality=72); ok+=1; log.append(f'{i} ok {img}')
    except Exception as e: log.append(f'{i} err {type(e).__name__} {e}'[:200])
open(f'{out}/log.txt','w').write('\n'.join(log)); print(ok,'images')
