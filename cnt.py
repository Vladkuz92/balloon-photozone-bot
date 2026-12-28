import re,json,os,html
from io import BytesIO
from urllib.parse import urljoin,urlparse
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
import bot
BAL=re.compile(r"balloon|ballon|globos|balion|bóng bay|בלונ|bal[oõ]es|bal[aã]o|palloncin|μπαλ[οό]ν|lufi|léggömb|balon|baloane|ballong|õhupall|ilmapallo|バルーン|балон|шар|气球|氣球|풍선|ลูกโป่ง",re.I)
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

def G(u):
    try: return bot.get(u,20)
    except Exception as e: print("DIR !!",u,str(e)[:80]);return None
drows=[]
def put(c,x,rx=None):
    if (c,x,rx) not in drows: drows.append((c,x,rx))

for u in ("https://minupidu.ee/ru/kuulutuse-kategooria/oformlenie-i-poligrafiya/dekor-pomeshhenij-i-shary/","https://minupidu.ee/et/kuulutuse-kategooria/foto-ja-video/fotoseinad/","https://www.eventsource.ca/","https://www.bridestory.com/","https://www.kasal.com/","https://www.wedmegood.com/vendors/all/wedding-decorators/","https://www.poptop.uk.com/","https://www.weddingsonline.ie/","https://www.eventpeppers.com/de","https://www.oferteo.pl/dekoracje-balonowe","https://www.weddingbazaar.com/","https://www.mywedding.cz/","https://www.svatba.cz/","https://www.mojasvadba.sk/","https://www.mojasvadba.sk/katalog/svadobna-vyzdoba/","https://www.zankyou.es/","https://www.lagzi.hu/","https://www.gamos.gr/","https://www.ido.lt/","https://www.partyslate.com/vendors/balloon-decor","https://www.gigsalad.com/","https://www.thebash.com/balloon-decor","https://www.peerspace.com/","https://www.eventective.com/","https://www.pulmad.ee/","https://www.precos.lv/","https://hochzeitsportal24.de/","https://www.mariages.net/"):
    r=G(u)
    if r:
        L=links(r.text[:2_000_000],r.url);B=[x for x in L if BAL.search(x+" "+L[x])];print("CNT D",r.url[:90],len(L),"шары",len(B),(B or list(L)[20:60:4])[:9])
# addtoevent
sup={}
q=["https://www.addtoevent.co.uk/listings/balloon-decorations"]
r=G(q[0]);T=r.text if r else ""
city=list(dict.fromkeys(re.findall(r'href="(?:https://www\.addtoevent\.co\.uk)?(/listings/balloon-decorations/[a-z-]+)"',T)))
pg=sorted(set(re.findall(r'[?&]page=(\d+)',T)));print("DIR ate города",len(city),city[:5],"стр",pg)
for x in ["https://www.addtoevent.co.uk"+z for z in (city or ["/listings/balloon-decorations/"+z for z in "london manchester birmingham leeds glasgow bristol liverpool edinburgh cardiff sheffield newcastle nottingham kent essex surrey".split()])][:60]+[q[0]+"?page=%d"%i for i in range(1,8)]:
    r=G(x)
    if r:
        for z in re.findall(r'href="(?:https://www\.addtoevent\.co\.uk)?(/suppliers/[a-z0-9-]+)',r.text): sup[z]=1
print("DIR ate",len(sup))
for z in list(sup): put("GB","https://www.addtoevent.co.uk"+z)
for u in [f"https://paslaugos.lt/{k}{p}" for k in ("dekoratoriai/gimtadieniu-dekoravimas","dekoratoriai/krikstynu-dekoravimas","vaiku-svenciu-dekoravimas","imoniu-verslo-renginiu-dekoravimas","dekoraciju-nuoma","vestuviu-dekoravimas","dekoratoriai","kaledinis-dekoravimas") for p in ("","?page=2","?page=3","?page=4")]+list(("https://paslaugos.lt/balionai-helio-balionai","https://paslaugos.lt/fotosieneles-nuoma","https://paslaugos.lt/fotosieneles-nuoma?page=2","https://paslaugos.lt/svenciu-dekoravimas","https://paslaugos.lt/balionai-helio-balionai/vilniuje","https://paslaugos.lt/balionai-helio-balionai/kaune","https://paslaugos.lt/balionai-helio-balionai/klaipedoje","https://paslaugos.lt/balionai-helio-balionai/siauliuose","https://paslaugos.lt/balionai-helio-balionai/panevezyje","https://paslaugos.lt/balionai-helio-balionai/alytuje","https://paslaugos.lt/balionai-helio-balionai/palangoje","https://paslaugos.lt/balionai-helio-balionai/marijampoleje","https://paslaugos.lt/fotosieneles-nuoma/vilniuje","https://paslaugos.lt/fotosieneles-nuoma/kaune","https://paslaugos.lt/fotosieneles-nuoma/klaipedoje","https://paslaugos.lt/fotosieneles-nuoma/siauliuose","https://paslaugos.lt/fotosieneles-nuoma/panevezyje","https://paslaugos.lt/fotosieneles-nuoma/alytuje","https://paslaugos.lt/fotosieneles-nuoma/palangoje","https://paslaugos.lt/fotosieneles-nuoma/marijampoleje","https://paslaugos.lt/svenciu-dekoravimas/vilniuje","https://paslaugos.lt/svenciu-dekoravimas/kaune","https://paslaugos.lt/svenciu-dekoravimas/klaipedoje","https://paslaugos.lt/svenciu-dekoravimas/siauliuose","https://paslaugos.lt/svenciu-dekoravimas/panevezyje","https://paslaugos.lt/svenciu-dekoravimas/alytuje","https://paslaugos.lt/svenciu-dekoravimas/palangoje","https://paslaugos.lt/svenciu-dekoravimas/marijampoleje")):
    r=G(u)
    if r:
        for z in re.findall(r'href="(/[a-z0-9-]+-[a-z]{2}\d{2,4})"',r.text): put("LT","https://paslaugos.lt"+z)
for c,u,pat in (("LV","https://svetki.com/lv/categories/decor-styling-balloon-decorations",r'https://svetki\.com/lv/services/[a-z0-9-]+'),("LV","https://svetki.com/lv/categories/decor-styling-balloon-decorations?page=2",r'https://svetki\.com/lv/services/[a-z0-9-]+'),("SK","https://bridee.sk/dodavatelia/typ/fotostena",r'https://bridee\.sk/dodavatelia/[a-z0-9-]+(?=")'),("SK","https://bridee.sk/dodavatelia/typ/balonova-vyzdoba",r'https://bridee\.sk/dodavatelia/[a-z0-9-]+(?=")'),("SK","https://bridee.sk/dodavatelia/typ/svadobna-vyzdoba",r'https://bridee\.sk/dodavatelia/[a-z0-9-]+(?=")'),
  ("EE","https://minupidu.ee/et/kuulutuse-kategooria/foto-ja-video/fotoseinad/",r'https://minupidu\.ee/[a-z/]*(?:kuulutus|listing|teenus)[a-z]*/[a-z0-9-]+/(?=")'),("EE","https://minupidu.ee/ru/kuulutuse-kategooria/oformlenie-i-poligrafiya/dekor-pomeshhenij-i-shary/",r'https://minupidu\.ee/[a-z/]*(?:kuulutus|listing|teenus)[a-z]*/[a-z0-9-]+/(?=")')):
    r=G(u)
    if r:
        z=list(dict.fromkeys(re.findall(pat,r.text)));print("DIR",u,len(z),z[:4])
        for x in z: put(c,x+"/galeria" if c=="SK" else x)
have={s["url"].rstrip("/") for s in bot._load("sources.json",[])}
drows=[x for x in drows if x[1].rstrip("/") not in have]
print("CNT страниц",len(drows))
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
    c,u,rx=r
    try:
        q=bot.get(u,20);t=q.text[:2_500_000];n=len(BAL.findall(bot.clean_text(t,60000)))
        if n<2: return dict(c=c,u=u,err="не про шары")
        if bot.is_russian(q.url,bot.clean_text(t,20000)): return dict(c=c,u=u,err="ru?")
        if rx:
            it=[]
            for x in dict.fromkeys(re.findall(rx,t)): it.append({"title":"","link":u,"date":"","text":"","img":x})
        else: it=bot.gallery_items(t,q.url)
        if len(it)<5: return dict(c=c,u=u,err="мало фото %d"%len(it))
        s=shots(it[:14],14)
        if len(s)<5: return dict(c=c,u=u,err="нет крупных фото %d из %d"%(len(s),len(it)))
        return dict(c=c,u=u,page=q.url,n=len(it),ok=round(len(s)/min(len(it),14),2),good=len(s),title=str(n)+" "+bot.page_title(t)[:80],s=s[:7],err="")
    except Exception as e: return dict(c=c,u=u,err=str(e)[:70])
with ThreadPoolExecutor(12) as p: res=list(p.map(dprobe,drows[:900]))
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
