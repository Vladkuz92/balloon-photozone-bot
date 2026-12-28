import re,bot,os,json
from io import BytesIO
from urllib.parse import urljoin,urlparse
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
S=[(l.split()[0],u) for l in open("fl.txt") for u in l.split()[1:]]
try:
    have={urlparse(s["url"]).path.strip("/") for s in json.load(open("sources.json")) if "paslaugos.lt" in s["url"]}
    for u in ("https://paslaugos.lt/vestuviu-dekoravimas","https://paslaugos.lt/vestuvine-floristika","https://paslaugos.lt/foto-sieneles-nuoma"):
        try:
            for p in dict.fromkeys(re.findall(r'href=["\'](?:https://paslaugos\.lt)?/([a-z0-9-]+-[a-z]{2}\d{2,4})["\']',bot.get(u).text)):
                if p not in have and ("LT","paslaugos.lt/"+p) not in S: S.append(("LT","paslaugos.lt/"+p))
        except Exception as e: print("CNT каталог",u,str(e)[:80])
except Exception as e: print("CNT",e)
GAL=re.compile(r"galer|galler|portfol|work|wedding|event|project|proyect|projet|realiza|boda|matrimon|mariage|hochzeit|casament|casam|decor|install|ceremon|backdrop|our-|referen|styling|inspir",re.I)
BAD=re.compile(r"\.(css|js|png|jpe?g|svg|xml|pdf|webp|ico)|wp-json|/feed|contact|about|privacy|cart|account|shop|product|terms|faq|bouquet|login",re.I)
def dom(u): return urlparse(u).netloc.replace("www.","")
def one(cu):
    c,u=cu;o=dict(c=c,u=u,err="",pages=[],s=[])
    r=None
    for pre in ("https://","https://www."):
        try: r=bot.get(pre+u,15);break
        except Exception as e: o["err"]=str(e)[:70]
        if "/" in u: break
    if r is None: return o
    o["err"]="";t=r.text[:2000000];o["title"]=bot.page_title(t)[:50];o["final"]=r.url
    o["ru"]=bot.is_russian(r.url,bot.clean_text(t,20000))
    L=[]
    if "/" not in u:
        L=[y for y in dict.fromkeys(urljoin(r.url,x.strip()) for x in re.findall(r'href=["\']([^"\'#?]+)',t)) if dom(y)==dom(r.url) and GAL.search(urlparse(y).path) and not BAD.search(y)]
        L.sort(key=lambda y:(0 if re.search("galer|galler|portfol|install|ceremon|backdrop",y,re.I) else 1,len(y)))
    best=[]
    for y in [r.url]+L[:9]:
        try:
            q=r if y==r.url else bot.get(y,15);it=bot.gallery_items(q.text[:2000000],q.url);best.append((len(it)+(8 if y!=r.url and len(it)>7 else 0),y,it))
        except Exception: pass
    best.sort(key=lambda z:-z[0]);o["pages"]=[(b[1],len(b[2])) for b in best[:5]]
    for n,y,it in best[:2]:
        sh=[]
        for x in it[:1]+it[2:22]:
            if len(sh)>=8: break
            try: sh+=bot.fetch_photos(bot.load_page(x,{"kind":"gallery"})[1],[p[2] for p in sh],limit=1)
            except Exception: pass
        if len(sh)>len(o["s"]): o["s"]=sh;o["best"]=y
        if len(sh)>=6: break
    for i,p in enumerate(o["s"]): o["s"][i]=bot.small(p[1],220)
    return o
def safe(x):
    try: return one(x)
    except Exception as e: return dict(c=x[0],u=x[1],err="сбой "+str(e)[:60],pages=[],s=[])
with ThreadPoolExecutor(20) as p: R=list(p.map(safe,S))
os.makedirs("preview",exist_ok=True)
G=[o for o in R if len(o["s"])>=3]
for k in range(0,len(G),9):
    s=Image.new("RGB",(1520,9*160),"white");d=ImageDraw.Draw(s)
    for j,o in enumerate(G[k:k+9]):
        d.text((4,j*160+1),f"{k+j} {o['c']} {o['u']} -> {o['best'][:110]}",fill="black",font_size=13)
        for i,q in enumerate(o["s"]): m=Image.open(BytesIO(q));m.thumbnail((186,138));s.paste(m,(i*190,j*160+18))
    s.save(f"preview/s{k//9:02d}.jpg",quality=78)
open("preview/post.txt","w").write("ok")
json.dump([{k:v for k,v in o.items() if k!="s"} for o in G],open("preview/good.json","w"),ensure_ascii=False,indent=0)
print("CNT всего",len(S),"с фото",len(G))
for o in R:
    if len(o["s"])<3: print("CNT -",o["c"],o["u"],o["err"] or f"фото {len(o['s'])} {o['pages'][:2]}")
for i,o in enumerate(G): print("CNT",i,o["c"],o["u"],o.get("title"),"RU" if o.get("ru") else "",o["best"],o["pages"][:3])
