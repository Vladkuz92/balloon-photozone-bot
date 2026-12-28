import re,json,os,html
from io import BytesIO
from urllib.parse import urljoin,urlparse
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
import bot
BAL=re.compile(r"balloon|ballon|globos|bal[oõ]es|bal[aã]o|palloncin|μπαλ[οό]ν|lufi|léggömb|balon|baloane|ballong|õhupall|ilmapallo|バルーン|балон|шар|气球|氣球|풍선|ลูกโป่ง",re.I)
GAL=re.compile(r"galer|galler|galéri|galeri|portfol|portafol|our-?work|recent-?work|works|projec|proyect|projet|realiz|realis|réalis|trabaj|trabalh|foto|photo|bilder|refer|calism|çalış|instal|event|decor|deco|dekor|arch|garland|girland|guirnal|balloon|ballon|balon|balo|globo|case|lavori|allestim|μπαλ|corporate|wedding|birthday",re.I)
STRONG=re.compile(r"galer|galler|galéri|portfol|portafol|our-?work|recent-?work|realiza|realisa|trabaj|trabalh|refer|calism|works|projec|proyect|lavori|gallery",re.I)
BADH=re.compile(r"facebook|instagram|twitter|x\.com|youtu|pinterest|tiktok|linkedin|google|goo\.gl|whatsapp|wa\.me|yelp|apple\.|amazon|paypal|wordpress\.org|gravatar|wix\.com|shopify\.com|cloudflare|t\.me|vimeo|trustpilot|tripadvisor|gov\b|wikipedia|maps\.|schema\.org|w3\.org|jotform|calendly|mailto|bit\.ly|linktr|\.ru$|\.ru/|elfsight|godaddy|squarespace\.com$|weebly\.com$|etsy|ebay|theknot|weddingwire|thumbtack|easyweddings",re.I)
def host(u): return (urlparse(u).hostname or "").lower().removeprefix("www.")
def links(page,base):
    out={}
    for h,t in re.findall(r"""(?is)<a\b[^>]*?href=["']([^"'#]+)[^>]*>(.*?)</a>""",page):
        u=urljoin(base,html.unescape(h.strip()))
        if u.startswith("http"): out.setdefault(u.split("#")[0],bot.clean_text(t,80))
    return out
known={host(s["url"]) for s in bot._load("sources.json",[]) if s.get("active")}
def expand(row):
    c,u=row
    try: r=bot.get(u,20)
    except Exception as e: print("LIST !!",u,str(e)[:80]);return []
    L=links(r.text[:3_000_000],r.url);h=host(r.url)
    ext=[x for x in L if host(x)!=h and not BADH.search(host(x)+"/")]
    # адреса сайтов простым текстом
    ext+=["http://"+m for m in re.findall(r"\bwww\.[a-z0-9-]+\.(?:co\.uk|com\.au|co\.za|com|net|org|ca|ie|uk)\b",r.text,re.I)]
    inn=[x for x in L if host(x)==h and x!=r.url and (re.search(r"balloon|ballon|directory|member|profile",x,re.I))][:60]
    def one(x):
        try: q=bot.get(x,15)
        except Exception: return []
        K=links(q.text[:2_000_000],q.url)
        return [y for y in K if host(y)!=h and not BADH.search(host(y)+"/")]+["http://"+m for m in re.findall(r"\bwww\.[a-z0-9-]+\.(?:co\.uk|com\.au|co\.za|com|net|org|ca|ie|uk)\b",q.text,re.I)]
    with ThreadPoolExecutor(8) as p:
        for z in p.map(one,inn): ext+=z
    from collections import Counter
    cc=Counter(host(x) for x in ext);res={}
    for x in ext:
        if h not in host(x): res.setdefault(host(x),x)
    print("LIST ok",u,"внутр.",len(inn),"сайтов",len(res))
    return [(c,x) for x in res.values()]
rows=[l.split() for l in open("cand.txt") if l.strip()]
rows=[r for r in rows if host(r[1]) not in known]
# страницы мастеров в каталогах: каждая - отдельный источник
def vend(row):
    c,u=row;out={}
    try: r=bot.get(u,20)
    except Exception as e: print("DIR !!",u,str(e)[:90]);return []
    h=host(r.url);L=links(r.text[:3_000_000],r.url)
    lv1=[x for x in L if host(x)==h and x!=r.url]
    cats=[x for x in lv1 if BAL.search(x) or re.search(r"supplier|dodavat|services?/|directory|foto|dekor",x)][:70]
    def one(x):
        try: q=bot.get(x,15)
        except Exception: return []
        return [y for y in links(q.text[:2_000_000],q.url) if host(y)==h and BAL.search(y+" "+links(q.text[:2_000_000],q.url).get(y,""))]
    for x in cats: out[x]=1
    with ThreadPoolExecutor(8) as p:
        for z in p.map(one,cats[:40]):
            for y in z: out[y]=1
    print("DIR ok",u,"страниц",len(lv1),"похожих",len(out),list(out)[:4]);return [(c,x) for x in out]
drows=[]
with ThreadPoolExecutor(5) as p:
    for z in p.map(vend,[l.split() for l in open("dirs.txt") if l.strip()]):
        for c,x in z:
            x=x.split("?")[0] if "paslaugos" in x or "svetki" in x else x
            if x not in {q for _,q in drows} and x.rstrip("/") not in {s["url"].rstrip("/") for s in bot._load("sources.json",[])}: drows.append((c,x))
print("CNT страниц каталогов",len(drows),"сайтов",len(rows))
def shots(items,limit,used=()):
    got=[]
    for it in items:
        if len(got)>=limit: break
        try: got+=bot.fetch_photos(bot.load_page(it,{"kind":"gallery"})[1],[p[2] for p in got]+list(used),limit=1)
        except Exception: pass
    return got
def probe(row):
    c,u=row;root=f"{urlparse(u).scheme}://{urlparse(u).netloc}/"
    pages={};err="";pool={}
    for x in dict.fromkeys([u,root]):
        try: r=bot.get(x,20)
        except Exception as e: err=str(e)[:90];continue
        t=r.text[:2_500_000]
        if bot.is_russian(r.url,bot.clean_text(t,20000)): return dict(c=c,u=u,err="ru?")
        pages[r.url]=t
        for y,tx in links(t,r.url).items():
            if host(y)==host(r.url) and (GAL.search(urlparse(y).path) or STRONG.search(tx)) and not re.search(r"\.(jpe?g|png|webp|pdf)$|/cart|/product/|/producto/|/tag/|/feed",y,re.I): pool[y]=(2 if STRONG.search(urlparse(y).path+" "+tx) else 0)+(1 if BAL.search(y) else 0)
    if not pages: return dict(c=c,u=u,err=err)
    if not any(len(BAL.findall(t))>=4 for t in pages.values()): return dict(c=c,u=u,err="не про шары")
    for y in sorted(pool,key=lambda k:-pool[k])[:9]:
        if y in pages: continue
        try:r=bot.get(y,20);pages[r.url]=r.text[:2_500_000]
        except Exception: pass
    best=None
    for y,t in pages.items():
        if not BAL.search(t): continue
        try: it=bot.gallery_items(t,y)
        except Exception: continue
        if len(it)<4: continue
        s=shots(it[:14],14);sc=len(s)*(1.0 if len(it)<14 else 1+min(len(it),60)/60)*(1.25 if STRONG.search(y) else 1)
        if s and (not best or sc>best[0]): best=(sc,y,len(it),s,len(s)/min(len(it),14),bot.page_title(t))
    if not best: return dict(c=c,u=u,err="нет крупных фото")
    return dict(c=c,u=u,page=best[1],n=best[2],ok=round(best[4],2),good=len(best[3]),title=best[5][:80],s=best[3][:7],err="")
def safe(r):
    try: return probe(r)
    except Exception as e: return dict(c=r[0],u=r[1],err="сбой "+str(e)[:60])
def dprobe(r):
    c,u=r
    try:
        q=bot.get(u,20);t=q.text[:2_500_000]
        if len(BAL.findall(bot.clean_text(t,60000)))<4: return dict(c=c,u=u,err="не про шары")
        if bot.is_russian(q.url,bot.clean_text(t,20000)): return dict(c=c,u=u,err="ru?")
        it=bot.gallery_items(t,q.url)
        if len(it)<5: return dict(c=c,u=u,err="мало фото")
        s=shots(it[:14],14)
        if len(s)<5: return dict(c=c,u=u,err="нет крупных фото")
        return dict(c=c,u=u,page=q.url,n=len(it),ok=round(len(s)/min(len(it),14),2),good=len(s),title=bot.page_title(t)[:80],s=s[:7],err="")
    except Exception as e: return dict(c=c,u=u,err=str(e)[:70])
with ThreadPoolExecutor(20) as p: res=list(p.map(safe,rows))
with ThreadPoolExecutor(12) as p: res+=list(p.map(dprobe,drows[:450]))
good=[r for r in res if not r["err"] and r["good"]>=4]
os.makedirs("preview",exist_ok=True)
for k in range(0,len(good),8):
    s=Image.new("RGB",(1330,8*165),"white");d=ImageDraw.Draw(s)
    for j,r in enumerate(good[k:k+8]):
        d.text((4,j*165+1),f"{k+j}. [{r['c']}] {r['page'][:120]} | записей {r['n']}",fill="black",font_size=13)
        for i,q in enumerate(r["s"]):
            m=Image.open(BytesIO(q[1]));m.thumbnail((186,143));s.paste(m,(i*190,j*165+18))
    s.save(f"preview/s{k//8:02d}.jpg",quality=80)
json.dump([{k:v for k,v in r.items() if k!="s"} for r in good],open("preview/found.json","w"),ensure_ascii=False,indent=0)
json.dump([{k:v for k,v in r.items() if k!="s"} for r in res if r not in good],open("preview/bad.json","w"),ensure_ascii=False,indent=0)
open("preview/post.txt","w").write("ok")
print("CNT годных по сайту",len(good))
