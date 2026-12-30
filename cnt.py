import json,re,os,time,bot,core
from io import BytesIO
from urllib.parse import urljoin,urlparse
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
rows=[l.strip().split("|",3) for l in open("big.txt") if l.count("|")==3]
IDX=re.compile(r"/(works?|projects?|portfolio|cases?|case-studies|our-work|realisations|gallery|galleries|events|installations|achievements|weddings|exhibitions|selected-work)/?$",re.I)
def idxs(url):
    try: page=bot.get(url).text
    except Exception: return []
    h=(urlparse(url).hostname or "").replace("www.","")
    L=[urljoin(url,x) for x in re.findall(r'href=["\']([^"\'#?]+)',page)]
    return list(dict.fromkeys(x for x in L if h in (urlparse(x).hostname or "") and IDX.search(urlparse(x).path)))[:3]
def one(src):
    try: items=bot.collect(src)
    except Exception as e: return src,None,str(e)[:80]
    shots=[];good=0
    page=src["kind"]=="page"
    its=items if page else [i for i in items if core.normalize_link(i["link"])!=core.normalize_link(src["url"])]
    for it in its[:24 if src["kind"]=="gallery" else 6]:
        try: s=bot.fetch_photos(bot.load_page(it,src)[1],[p[2] for p in shots],limit=1 if src["kind"]=="gallery" else 8,tries=20)
        except Exception: s=[]
        good+=len(s)>=(1 if src["kind"]=="gallery" else 3)
        shots+=s if page else s[:2]
        if len(shots)>=8 and src["kind"]=="gallery": break
    return src,dict(id=src["id"],name=src["name"],country=src["country"],url=src["url"],kind=src["kind"],n=len(items),good=good,last="",ex=[i["title"][:60] for i in its[:6]],shots=shots[:8]),""
rows=json.load(open("big_ready.json"))
with ThreadPoolExecutor(10) as p: R=list(p.map(one,rows))
for r,x,e in R: print('CNT',r['id'],r['kind'],e or (x['n'],x['good'],x['ex'][:3]))

os.makedirs("preview",exist_ok=True);ok=[b for _,b,_ in R if b]
for r,b,e in R:
    if not b: print("CNT НЕТ",r["name"],e)
for k in range(0,len(ok),8):
    S=Image.new("RGB",(1520,1320),"white");d=ImageDraw.Draw(S)
    for j,b in enumerate(ok[k:k+8]):
        d.text((4,j*165+1),f"{k+j}. [{b['country']}] {b['name']} | {b['url'][:80]} | {b['kind']} n{b['n']} good{b['good']} {b['last']}".encode("latin1","replace").decode("latin1"),fill="black")
        for m,s in enumerate(b["shots"]):
            im=Image.open(BytesIO(s[1]));im.thumbnail((186,143));S.paste(im,(m*190,j*165+17))
    S.save(f"preview/s{k//8:02d}.jpg",quality=80)
for b in ok: del b["shots"]
json.dump(ok,open("preview/found.json","w"),ensure_ascii=False,indent=0);open("preview/post.txt","w").write("x")
print("CNT годных",len(ok),"из",len(rows))
