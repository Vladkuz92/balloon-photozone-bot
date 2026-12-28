import re,json,os,bot,feedparser,html
from io import BytesIO
from urllib.parse import quote,unquote
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
BAL=re.compile(r"ballo|globo|bal[oõaã]|palloncin|μπαλ|lufi|bong|バルーン|風船|шар|аэродиз|풍선|deko|decor|arch|garland|photo-?zone|фотозон|event",re.I)
def feed(path):
    u="https://www.pinterest.com/"+quote(path)+("/feed.rss" if "/" not in path else ".rss")
    r=bot.requests.get(u,headers=bot.BROWSER_HEADERS,timeout=20)
    if r.status_code!=200: return r.status_code,None
    f=feedparser.parse(r.content);out=[]
    for e in f.entries:
        s=e.get("summary") or e.get("description") or ""
        m=re.search(r"https://i\.pinimg\.com/[^\"'\s<>]+",s)
        if m: out.append((e.get("link",""),bot.clean_text(e.get("title"),200),m.group(0),e.get("published","")[:16],bot.clean_text(s,300)))
    return f.feed.get("title",""),out
def big(u): return [re.sub(r"pinimg\.com/[^/]+/","pinimg.com/736x/",u)]
def shots(it):
    g=[]
    for l,t,i,d,s in it[:16]:
        try: g+=bot.fetch_photos(big(i),[p[2] for p in g],limit=1)
        except Exception: pass
        if len(g)>=12: break
    return g
def one(r):
    c,n,p=r;guess=p.endswith("?guess");p=p.replace("?guess","")
    try:
        t,it=feed(p)
        if it is None: return [dict(c=c,n=n,p=p,err=str(t),guess=guess)]
        res=[]
        def rec(p,t,it):
            s=shots(it);nb=sum(bool(re.search(r"ballo|globo|balão|balões|palloncin|balon|lufi|バルーン|шар|풍선|bong b",x[1]+x[4],re.I)) for x in it)
            return dict(c=c,n=n,p=p,t=t,items=len(it),ph=len(s),bal=nb,last=it[0][3] if it else "",s=s[:7],err="" if len(s)>=5 else "мало фото",guess=guess,ex=[x[1][:70] for x in it[:2]])
        res.append(rec(p,t,it))
        if "/" not in p:
            h=bot.requests.get(f"https://www.pinterest.com/{quote(p)}/",headers=bot.BROWSER_HEADERS,timeout=20).text
            bs=[b for b in dict.fromkeys(unquote(x) for x in re.findall(r'"/'+re.escape(p.lower())+r'/([^/"]{3,90})/"',h.lower())) if not b.startswith("_")]
            res[0]["boards"]=len(bs)
            for b in [b for b in bs if re.search(r"ballo|globo|bal[oõ]|palloncin|шар|garland|arch|backdrop|photo|фото",b)][:3]:
                try:
                    t2,i2=feed(p+"/"+b)
                    if i2: res.append(rec(p+"/"+b,t2,i2))
                except Exception: pass
        return res
    except Exception as e: return [dict(c=c,n=n,p=p,err=str(e)[:60],guess=guess)]
rows=json.load(open("pins.json"))
with ThreadPoolExecutor(10) as ex: R=[z for x in ex.map(one,rows) for z in x]
good=[r for r in R if not r["err"]]
os.makedirs("preview",exist_ok=True)
for k in range(0,len(good),8):
    s=Image.new("RGB",(1330,8*165),"white");d=ImageDraw.Draw(s)
    for j,r in enumerate(good[k:k+8]):
        d.text((4,j*165+1),f"{k+j}. [{r['c']}] {r['p'].encode('ascii','replace').decode()[:90]} | pins {r['items']} ball {r['bal']} | {r['last']}",fill="black",font_size=13)
        for i,q in enumerate(r["s"]):
            m=Image.open(BytesIO(q[1]));m.thumbnail((186,143));s.paste(m,(i*190,j*165+18))
    s.save(f"preview/s{k//8:02d}.jpg",quality=80)
J=lambda x:[{k:v for k,v in r.items() if k!="s"} for r in x]
json.dump(J(good),open("preview/found.json","w"),ensure_ascii=False,indent=0);json.dump(J([r for r in R if r["err"]]),open("preview/bad.json","w"),ensure_ascii=False,indent=0)
open("preview/post.txt","w").write("ok");print("CNT годных",len(good),"из",len(R))
