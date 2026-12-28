import re,bot,os,json,feedparser,feedback as F
from io import BytesIO
from urllib.parse import urljoin,urlparse
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
fb,c,g=F.collect(True);print("CNT marks",[(v["post"],v["n"]) for v in [*fb["counts"].values(),*fb["people"].values()]],"notes",[n["post"] for n in fb["notes"]],"react",(F.call("getChat",chat_id=c) or {}).get("available_reactions","все"))
S="""https://www.prestonbailey.com/ https://mindyweiss.com/ https://www.davidstarkdesign.com/ https://www.colincowie.com/ https://www.davidtutera.com/ https://www.jovemeyer.com/ https://www.jeffleatham.com/ https://www.rafanellievents.com/ https://www.jungleeny.com/ https://www.feteny.com/ https://www.marcyblum.com/ https://www.partyslate.com/ https://www.partyslate.com/ideas/balloons https://www.marthastewart.com/ https://www.thelane.com/ https://thelane.com/""".split()
GAL=re.compile(r"galer|portfol|work|wedding|event|blog|journal|project|celebrat|social|press|stories|inspir|party|corporate|editorial|design",re.I)
def one(u):
    o=dict(u=u,err="",pages=[])
    try: r=bot.get(u,25)
    except Exception as e: o["err"]=str(e)[:110];return o
    t=r.text[:2500000];o["title"]=bot.page_title(t)[:60];o["final"]=r.url
    o["feed"]=0
    for tag in re.findall(r"(?is)<link\b[^>]+application/(?:rss|atom)\+xml[^>]*>",t)[:2]:
        h=re.search(r'href=["\']([^"\']+)',tag)
        try:
            i=bot.feed_items(bot.get(urljoin(r.url,h.group(1)),20).content);o["feed"]=max(o["feed"],len(i));o["last"]=i[0]["date"] if i else "";o["fb"]=sum("alloon" in x["title"]+x["text"] for x in i);o["feedurl"]=urljoin(r.url,h.group(1))
        except Exception: pass
    L=[y for y in dict.fromkeys(urljoin(r.url,x) for x in re.findall(r'href=["\']([^"\'#]+)',t)) if urlparse(y).netloc.replace("www.","")==urlparse(r.url).netloc.replace("www.","") and GAL.search(urlparse(y).path) and not re.search(r"\.(css|js|png|jpg|svg|xml)|wp-json|/feed",y)]
    best=[]
    for y in [r.url]+L[:14]:
        try:
            q=bot.get(y,20) if y!=r.url else r;it=bot.gallery_items(q.text[:2500000],q.url)
            o["pages"].append((y,len(it),len(re.findall("balloon",q.text,re.I))));best.append((len(it),y,it))
        except Exception as e: o["pages"].append((y,str(e)[:30],0))
    best.sort(key=lambda z:-z[0]);sh=[]
    for n,y,it in best[:3]:
        for x in it[:12]:
            if len(sh)>=7: break
            try: sh+=bot.fetch_photos(bot.load_page(x,{"kind":"gallery"})[1],[p[2] for p in sh],limit=1)
            except Exception: pass
        if len(sh)>=7: o["best"]=y;break
    o["s"]=sh;return o
with ThreadPoolExecutor(8) as p: R=list(p.map(one,S))
os.makedirs("preview",exist_ok=True)
for k in range(0,len(R),8):
    s=Image.new("RGB",(1330,8*165),"white");d=ImageDraw.Draw(s)
    for j,o in enumerate(R[k:k+8]):
        d.text((4,j*165+1),o["u"]+" "+o["err"][:60].encode("ascii","replace").decode(),fill="black",font_size=13)
        for i,q in enumerate(o.get("s",[])): m=Image.open(BytesIO(q[1]));m.thumbnail((186,143));s.paste(m,(i*190,j*165+18))
    s.save(f"preview/s{k//8}.jpg",quality=80)
open("preview/post.txt","w").write("ok")
for o in R: print("CNT",json.dumps({k:v for k,v in o.items() if k!="s"},ensure_ascii=False)[:1500],"фото",len(o.get("s",[])))
